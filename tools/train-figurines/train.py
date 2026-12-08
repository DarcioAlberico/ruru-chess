"""Train FigurineNet on font-disjoint open-license + procedural datasets and export self-contained ONNX."""

from __future__ import annotations

import argparse
import os
import time

import numpy as np
import onnx
import onnxruntime as ort
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from dataset import build_split_arrays
from model import FigurineNet, fuse_conv_bn
from preprocess import CLASSES


def evaluate(
    model: nn.Module,
    X: np.ndarray,
    y: np.ndarray,
    latin_flag: np.ndarray,
    batch_size: int = 256,
) -> dict[str, float]:
    model.eval()
    preds = []
    with torch.no_grad():
        for i in range(0, len(X), batch_size):
            xb = torch.from_numpy(X[i : i + batch_size])
            logits = model(xb)
            preds.append(logits.argmax(dim=1).numpy())
    pred = np.concatenate(preds)

    overall = float((pred == y).mean())
    per_cls = {c: float((pred[y == i] == i).mean()) for i, c in enumerate(CLASSES)}
    other_i = CLASSES.index("OTHER")
    tp_other = int(((pred == other_i) & (y == other_i)).sum())
    fp_other = int(((pred == other_i) & (y != other_i)).sum())
    fn_other = int(((pred != other_i) & (y == other_i)).sum())
    other_prec = tp_other / max(1, tp_other + fp_other)
    other_rec = tp_other / max(1, tp_other + fn_other)
    latin_acc = float((pred[latin_flag] == other_i).mean()) if latin_flag.any() else 1.0
    fig_mask = y != other_i
    fig_acc = float((pred[fig_mask] == y[fig_mask]).mean())

    return {
        "overall": overall,
        "fig_acc": fig_acc,
        "other_prec": other_prec,
        "other_rec": other_rec,
        "latin_kqrbn_reject": latin_acc,
        **{f"acc_{c}": per_cls[c] for c in CLASSES},
    }


def export_onnx(model: FigurineNet, out_path: str, opset: int = 17) -> int:
    fused = fuse_conv_bn(model).cpu().eval()
    dummy = torch.randn(4, 1, 32, 32, dtype=torch.float32)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    # Use legacy TorchScript exporter or dynamo=False so weights stay inline in one self-contained .onnx file
    torch.onnx.export(
        fused,
        (dummy,),
        out_path,
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=opset,
        do_constant_folding=True,
        dynamo=False,
    )
    # Re-save with onnx to guarantee zero external data files & clean metadata
    m = onnx.load(out_path)
    # Remove any external data references if present and validate
    onnx.checker.check_model(m)
    m.producer_name = "figurines-trainer"
    m.doc_string = "Chess figurine classifier [N,B,R,Q,K,OTHER], input [N,1,32,32] float32 (1 - gray/255)."
    onnx.save_model(m, out_path, save_as_external_data=False)
    # Remove any stray .data file if torch wrote one
    data_sidecar = out_path + ".data"
    if os.path.exists(data_sidecar):
        os.remove(data_sidecar)

    # Verify numerical parity between PyTorch fused model and Python onnxruntime
    sess = ort.InferenceSession(out_path, providers=["CPUExecutionProvider"])
    inp = dummy.numpy()
    with torch.no_grad():
        pt_out = fused(dummy).numpy()
    ort_out = sess.run(None, {"input": inp})[0]
    max_diff = float(np.max(np.abs(pt_out - ort_out)))
    assert max_diff < 1e-4, f"PyTorch vs ORT mismatch: {max_diff}"
    return os.path.getsize(out_path)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default=os.path.join(os.environ.get("TEMP", "."), "fignet-data"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "src", "server", "books", "figurines.onnx"))
    ap.add_argument("--train-per-piece", type=int, default=6500)
    ap.add_argument("--val-per-piece", type=int, default=1200)
    ap.add_argument("--epochs", type=int, default=22)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2.5e-3)
    ap.add_argument("--blurred", action="store_true", help="Train on 3x3 box-blurred glyphVec instead of raw 32x32")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)

    t0 = time.time()
    mode = "blurred" if args.blurred else "raw"
    print(f"[build] Generating font-disjoint datasets ({mode}) from {args.data_root} ...", flush=True)
    X_tr, y_tr, lat_tr = build_split_arrays(args.data_root, "train", args.train_per_piece, blurred=args.blurred, seed=args.seed)
    X_va, y_va, lat_va = build_split_arrays(args.data_root, "val", args.val_per_piece, blurred=args.blurred, seed=args.seed + 1000)
    print(f"[build] Train={len(X_tr)}, Val(unseen fonts)={len(X_va)} in {time.time() - t0:.1f}s", flush=True)

    train_loader = DataLoader(TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr)), batch_size=args.batch_size, shuffle=True)

    model = FigurineNet(num_classes=len(CLASSES), dropout=0.15)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] FigurineNet params={n_params:,}", flush=True)

    # Mild label smoothing improves probability calibration for downstream consensus/thresholds
    criterion = nn.CrossEntropyLoss(label_smoothing=0.03)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs, eta_min=1e-5)

    best_score = -1.0
    best_state = None
    for ep in range(1, args.epochs + 1):
        model.train()
        loss_sum = 0.0
        n_seen = 0
        for xb, yb in train_loader:
            optimizer.zero_grad(set_to_none=True)
            logits = model(xb)
            loss = criterion(logits, yb)
            loss.backward()
            optimizer.step()
            loss_sum += float(loss.item()) * len(yb)
            n_seen += len(yb)
        scheduler.step()

        metrics = evaluate(model, X_va, y_va, lat_va)
        score = metrics["overall"] + 0.5 * metrics["latin_kqrbn_reject"]
        if score > best_score:
            best_score = score
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        if ep == 1 or ep % 3 == 0 or ep == args.epochs:
            print(
                f"ep {ep:2d}/{args.epochs} | loss={loss_sum/n_seen:.4f} | "
                f"val={metrics['overall']*100:.2f}% fig={metrics['fig_acc']*100:.2f}% "
                f"otherP={metrics['other_prec']*100:.2f}% otherR={metrics['other_rec']*100:.2f}% "
                f"latinRej={metrics['latin_kqrbn_reject']*100:.2f}% | "
                f"N={metrics['acc_N']*100:.1f} B={metrics['acc_B']*100:.1f} R={metrics['acc_R']*100:.1f} "
                f"Q={metrics['acc_Q']*100:.1f} K={metrics['acc_K']*100:.1f} O={metrics['acc_OTHER']*100:.1f}",
                flush=True,
            )

    assert best_state is not None
    model.load_state_dict(best_state)
    final_m = evaluate(model, X_va, y_va, lat_va)
    print(f"[best {mode}] {final_m}", flush=True)

    size_bytes = export_onnx(model, args.out, opset=17)
    print(f"[export] Saved {args.out} ({size_bytes / 1024:.1f} KB, verified PyTorch==ORT)", flush=True)


if __name__ == "__main__":
    main()

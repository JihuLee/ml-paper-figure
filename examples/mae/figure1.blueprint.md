# Blueprint: MAE Figure 1

```yaml
figure: figure1
target: neurips               # viewBox 800 x 320 (2u = 1pt)
flow: left-to-right in two rows; (a) is L-shaped so that prediction, loss and target stack in its right column
questions:                    # expected answers, from paper.txt
  - {q: "What goes in and what comes out?", a: "In: an image cut into patches. Out, in pre-training: predicted pixels for the patches (the reconstructed image). After pre-training: the encoder's representation, used for recognition tasks.", source: "Sec. 3 Masking, Reconstruction target, MAE decoder"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "The asymmetric design: the encoder processes only the visible patches, without mask tokens; classical autoencoders do not have this asymmetry. A small decoder handles the full set.", source: "abstract; Sec. 3 first paragraph"}
  - {q: "What happens to the masked patches, and what does the encoder receive?", a: "A random 75% are removed; the encoder gets only the remaining 25% (4 of the 16 drawn).", source: "Sec. 3 Masking, MAE encoder"}
  - {q: "Where do mask tokens enter, and what do they stand for?", a: "After the encoder, before the decoder; each is the same shared, learned vector and marks a missing patch to be predicted.", source: "Sec. 3 MAE decoder; Fig. 1 caption"}
  - {q: "What is the prediction compared with, and on which patches?", a: "With the original pixels, by MSE, only on the masked patches.", source: "Sec. 3 Reconstruction target"}
  - {q: "What is kept after pre-training, and what does it receive then?", a: "Only the encoder; it gets full, unmasked images. The decoder is discarded.", source: "Fig. 1 caption; Sec. 3 MAE decoder"}
  - {q: "Why can MAE train a large encoder at low cost? (paper-specific)", a: "The encoder sees only the visible 25%; the full set goes only through the lightweight decoder.", source: "abstract; Sec. 3 MAE encoder, MAE decoder"}
unfold: {module: masking and re-insertion, kind: select, shows: "16 patches, 4 kept and 12 dropped (ghosts); the 4 go through the encoder and return to the same positions, with mask tokens in the other 12"}
stages:
  - id: a
    title: "(a) MAE pre-training"
    box: "L-shape: [12,10,776,174] plus right column [680,10,108,300]"
    modules:
      - {id: img,    kind: 4x4 patch picture, box: [26,58,80,80],  label: "image patches", source: "Sec. 3 Masking"}
      - {id: masked, kind: select grid, box: [137,58,80,80], label: "75% removed / at random", source: "Sec. 3 Masking"}
      - {id: vis,    kind: 4 patches, box: [248,58,18.5,80], label: "visible / 25%", source: "Sec. 3 MAE encoder"}
      - {id: enc,    kind: layer stack (series of Transformer blocks), role: proposed, box: [298,46,90,104], label: "Encoder", source: "Sec. 3 MAE encoder"}
      - {id: latent, kind: 4 tokens, box: [419,58,18.5,80], label: "encoded", source: "Sec. 3 MAE decoder (i)"}
      - {id: mtok,   kind: one token, label: "shared mask token", source: "Sec. 3 MAE decoder (ii)"}
      - {id: full,   kind: 4x4 token grid, box: [468,58,80,80], label: "full set", source: "Sec. 3 MAE decoder; Simple implementation (unshuffle)"}
      - {id: dec,    kind: smaller layer stack, role: train, box: [579,64,82,68], label: "Decoder", tag: "lightweight", source: "Sec. 3 MAE decoder (narrower, shallower)"}
      - {id: pred,   kind: 4x4 pixel mosaic, box: [694,58,80,80], label: "prediction", source: "Sec. 3 Reconstruction target"}
      - {id: loss,   kind: pill, label: "MSE", note: "only masked patches", source: "Sec. 3 Reconstruction target"}
      - {id: target, kind: 4x4 patch picture, box: [694,204,80,80], label: "original", source: "Sec. 3 Reconstruction target"}
  - id: b
    title: "(b) After pre-training"
    box: [12,196,656,114]
    modules:
      - {id: img2, kind: 4x4 patch picture (nothing removed), box: [26,229,68,68], source: "Fig. 1 caption: uncorrupted images, full sets of patches"}
      - {id: enc2, kind: layer stack, role: proposed, box: [298,229,90,68], label: "Encoder", source: "Fig. 1 caption"}
      - {id: [task0, task1, task2], kind: three thumbnails (classification, detection, segmentation), label: "recognition tasks", source: "Fig. 1 caption; Sec. 1; Sec. 4"}
      - {id: dec2, kind: ghost, label: "Decoder", note: discarded, source: "Fig. 1 caption"}
edges:
  - {from: img, to: masked, style: forward, source: "Sec. 3 Masking"}
  - {from: masked, to: vis, style: forward, source: "Sec. 3 Masking"}
  - {from: vis, to: enc, style: forward, source: "Sec. 3 MAE encoder"}
  - {from: enc, to: latent, style: forward, source: "Sec. 3 MAE encoder"}
  - {from: latent, to: full, style: forward, source: "Sec. 3 MAE decoder"}
  - {from: mtok, to: full, style: forward, source: "Sec. 3 MAE decoder"}
  - {from: full, to: dec, style: forward, source: "Sec. 3 MAE decoder"}
  - {from: dec, to: pred, style: forward, source: "Sec. 3 Reconstruction target"}
  - {from: pred, to: loss, style: loss, source: "Sec. 3 Reconstruction target"}
  - {from: target, to: loss, style: loss, source: "Sec. 3 Reconstruction target"}
  - {from: enc, to: enc2, style: forward, label: kept, note: weights carried over, source: "Fig. 1 caption"}
  - {from: img2, to: enc2, style: forward, label: "all patches", source: "Fig. 1 caption"}
  - {from: enc2, to: task0, style: forward, source: "Fig. 1 caption"}
colors: {visible patches and encoder: proposed, decoder: train, mask tokens: aux, loss: loss}
legend: none (every encoding is labelled where it appears)
math: none; the drawing needs no symbols, so no $...$ label waits for TeX
```

Decisions
- 4 x 4 patches with 4 visible, so exactly 25% are kept. Visible (row, column), counted from 0: (0,2), (1,1), (2,3), (3,1), at the same positions in the
  masked grid, full set, prediction and original. The column order is the row order, so a patch stays at one height from grid to list and back.
- Encoded token = orange ring with the mean colour of its patch (identity). Mask tokens are all identical (one shared vector).
- The prediction is computed from the drawn image (blurred, then averaged to 5 x 5 pixels per patch). It is a picture of "predicted pixels", not a model output.
- Prediction and original: masked patches framed in the loss colour; visible patches faded (no loss there). The prediction leaves out the sun and the left cloud, which no visible patch hints at.
- Encoder and decoder are layer stacks (both are series of Transformer blocks), not trapezoids; the smaller block with fewer slabs shows "narrower and shallower".
- One accent: visible patches, encoder and its "kept" arrow. The arrow (a) to (b) means the same trained encoder.
- assumed: the choice of three recognition thumbnails (classification, detection, segmentation), taken from the tasks evaluated in Sec. 1 and 4.
- Left out on purpose: linear patch projection, positional embeddings (mentioned in the caption), class token, shuffle/unshuffle, width-matching projection,
  the normalised-pixel variant, and all scores.

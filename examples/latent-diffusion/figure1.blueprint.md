```yaml
figure: figure1
target: neurips               # viewBox 800 x 324 (2u = 1pt)
flow: two rows; row 1 = the two training phases, row 2 = sampling, each left-to-right
questions:
  - {q: "What goes in and what comes out?", a: "Training: images (with paired conditions). Sampling: Gaussian noise plus a condition such as text goes in; an image comes out of the decoder.", source: "Sec. 3.1-3.3, Eq. 3", shown_by: "ends of (c); (a),(b) inputs"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "The diffusion model is trained and run in the small latent space of a pretrained autoencoder instead of on pixels, and its UNet gets cross-attention layers for general conditions.", source: "abstract; Sec. 1; Sec. 3.3", shown_by: "orange latent-space areas, UNets, cross-attention bars"}
  - {q: "What does the new part do to what it receives?", a: "The UNet takes a noisy latent and, step by step, turns it into a clean latent.", source: "Sec. 3.2 (T..1 denoising)", shown_by: "four latent states in (c)"}
  - {q: "What happens only in training, and what also runs at sampling?", a: "Training only: image encoder, adding noise, noise-prediction loss. Sampling: UNet, condition encoder and decoder (the decoder is trained in the first phase with the encoder).", source: "Sec. 1, 3.1, 3.2, Eq. 2-3", shown_by: "(a),(b) against (c)"}
  - {q: "Where does the condition enter, and how often do the UNet and the decoder run during sampling?", a: "Through cross-attention inside the UNet at every denoising step; the UNet runs many times, the decoder once at the end.", source: "Sec. 3.3 Eq. 3; Sec. 3.2 last paragraph (single pass through D)", shown_by: "dashed bus into every UNet; headers of the two regions of (c)"}
unfold: {module: sampling UNet, kind: iterate, shows: "one latent grid at four noise levels; all four are sqrt(abar)*z + sqrt(1-abar)*eps with one z and one eps; the decoded picture is the scene z was computed from"}
stages:
  - id: a
    title: "(a) Train Autoencoder Once"
    box: [12, 10, 320, 140]
    modules:
      - {id: a-img, kind: thumbnail, box: [26, 66, 48, 48], label: image, dims: "H×W×3", source: "Sec. 3.1"}
      - {id: a-enc, kind: trapezoid-encoder, role: frozen, box: [94, 62, 40, 56], label: Encoder, source: "Sec. 3.1 (script E)"}
      - {id: a-z, kind: latent-grid 8x8, box: [156, 74, 32, 32], label: latent, dims: "h×w×c", source: "Sec. 3.1"}
      - {id: a-dec, kind: trapezoid-decoder, role: frozen, box: [210, 62, 40, 56], label: Decoder, source: "Sec. 3.1 (script D)"}
      - {id: a-rec, kind: thumbnail, box: [270, 66, 48, 48], label: "decoded image", source: "Sec. 3.1"}
  - id: b
    title: "(b) Train Latent Diffusion Model (LDM)"
    box: [342, 10, 446, 140]
    modules:
      - {id: b-img, kind: thumbnail, source: "Eq. 2: E(x)"}
      - {id: b-enc, kind: trapezoid-encoder, role: frozen, source: "Sec. 1 (stage trained once); Sec. 4.2 'we train diffusion models in a fixed space'"}
      - {id: b-z, kind: latent-grid, label: latent, source: "Sec. 3.2"}
      - {id: b-eps, kind: noise-grid, label: noise, source: "Eq. 2: epsilon ~ N(0,1)"}
      - {id: b-add, kind: op-add, source: "forward process, Sec. 3.2"}
      - {id: b-zt, kind: latent-grid, label: noisy latent, source: "Sec. 3.2: z_t"}
      - {id: b-unet, kind: UNet hourglass with cross-attention bars, role: proposed, label: UNet, source: "Sec. 3.2, 3.3"}
      - {id: b-cond, kind: word, label: condition, source: "Eq. 3"}
      - {id: b-pred, kind: noise-grid (added noise + small error), label: predicted noise, source: "Eq. 2-3"}
      - {id: b-loss, kind: pill, role: loss, label: loss, source: "Eq. 2-3"}
  - id: c
    title: "(c) Sample"
    box: [12, 160, 776, 154]
    regions: ["Latent space: remove predicted noise, many steps", "Pixel space: decode once"]
    modules:
      - {id: c-y, kind: text chip, label: "a boat at sunset", source: "Sec. 3.3 (y such as text); wording illustrative"}
      - {id: c-tau, kind: trapezoid-encoder, role: aux, label: "Condition Encoder", source: "Sec. 3.3 (tau_theta)"}
      - {id: [c-s1, c-s2, c-s3, c-s4], kind: latent-grid, label: "noise (first), clean latent (last)", source: "Sec. 3.2"}
      - {id: [c-u1, c-u2, c-u3], kind: same UNet, role: proposed, source: "Sec. 3.2-3.3"}
      - {id: c-more, kind: dots for the steps in between, source: "Sec. 3.2"}
      - {id: c-dec, kind: trapezoid-decoder, role: frozen, label: Decoder, source: "Sec. 3.2: single pass through D"}
      - {id: c-out, kind: thumbnail, label: image, source: "Sec. 3.2"}
edges:
  - {from: a-img, to: a-enc, style: forward, source: "Sec. 3.1"}
  - {from: a-enc, to: a-z, style: forward, source: "Sec. 3.1"}
  - {from: a-z, to: a-dec, style: forward, source: "Sec. 3.1"}
  - {from: a-dec, to: a-rec, style: forward, source: "Sec. 3.1"}
  - {from: b-img, to: b-enc, style: forward, source: "Eq. 2"}
  - {from: b-enc, to: b-z, style: forward, source: "Eq. 2"}
  - {from: b-z, to: b-add, style: forward, source: "Eq. 2"}
  - {from: b-eps, to: b-add, style: forward, source: "Eq. 2"}
  - {from: b-add, to: b-zt, style: forward, source: "Eq. 2"}
  - {from: b-zt, to: b-unet, style: forward, source: "Eq. 2"}
  - {from: b-unet, to: b-pred, style: forward, source: "Eq. 2"}
  - {from: b-pred, to: b-loss, style: loss, source: "Eq. 2"}
  - {from: b-eps, to: b-loss, style: loss, source: "Eq. 2"}
  - {from: b-cond, to: b-unet, style: conditioning, source: "Eq. 3"}
  - {from: c-y, to: c-tau, style: conditioning, source: "Sec. 3.3"}
  - {from: c-tau, to: [c-u1, c-u2, c-u3], style: conditioning, label: cross-attention at every step, source: "Sec. 3.3, Eq. 3"}
  - {from: c-s1, to: c-u1, style: forward, source: "Sec. 3.2"}
  - {from: c-u1, to: c-s2, style: forward, source: "Sec. 3.2"}
  - {from: c-s2, to: c-u2, style: forward, source: "Sec. 3.2"}
  - {from: c-more, to: c-s3, style: forward, source: "Sec. 3.2"}
  - {from: c-s3, to: c-u3, style: forward, source: "Sec. 3.2"}
  - {from: c-u3, to: c-s4, style: forward, source: "Sec. 3.2"}
  - {from: c-s4, to: c-dec, style: forward, source: "Sec. 3.2"}
  - {from: c-dec, to: c-out, style: forward, source: "Sec. 3.2"}
colors: {autoencoder: frozen blue, UNet and latent-space areas: proposed orange, condition path: aux purple, loss: loss}
legend: none. Every line style is labelled where it occurs (condition, loss) and every region has its name.
badges: none. The panel titles already say what is trained when.
notes:
  - module names above the shapes, data names below
  - "no TeX here, so words are drawn; swap in when TeX is available: image -> $x$, latent -> $z$, noise -> $\\epsilon$, noisy latent -> $z_t$, predicted noise -> $\\epsilon_\\theta$, Encoder -> $\\mathcal{E}$, Decoder -> $\\mathcal{D}$, Condition Encoder -> $\\tau_\\theta$, loss -> $L_{LDM}$"
  - "left out on purpose: autoencoder losses, latent regularisation, concatenation conditioning, the time input of the UNet"
```

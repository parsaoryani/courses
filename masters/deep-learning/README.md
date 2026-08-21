# Deep Learning

Instructor: Dr. Soleymani
Institution: Sharif University
Semester: Spring 1404 (2025)

## Course structure (from syllabus)
- Module 1 (Lectures 1–3): Intro to deep learning, ML review, MLPs, universal approximation, backpropagation
- Module 2 (Lectures 4–6): Optimization I/II, generalization
- Module 3 (Lectures 7–12): training techniques, CNNs, visualization, segmentation, detection, RNNs/LSTMs, word embeddings, language modeling
- Module 4 (Lectures 13–14): attention, transformers, BERT/T5/GPT/ViT
- Module 5 (Lectures 15–17): LLMs I/II/III, state-space models
- Module 6 (Lectures 19–23): VAEs, GANs, diffusion models (I–V)
- Module 7 (Lectures 24–28): self-supervised/contrastive learning, CLIP, DALL-E, GNNs, understanding deep networks

## Topics covered
- MLPs and backpropagation
- Optimization and generalization
- CNNs
- RNNs and LSTMs
- Attention and Transformers
- Large language models
- State-space models
- VAEs and GANs
- Diffusion models
- Self-supervised learning
- CLIP and foundation models
- Graph neural networks

## Syllabus
- Neural network foundations
- Modern deep learning architectures
- Optimization and training workflow
- Representation learning and transfer
- Generative and multimodal models

## Homework 1: PyTorch Fundamentals & Neural Networks from Scratch (3 parts)

### Part 1 — PyTorch Basics
- Tensor creation, indexing, slicing, mutation, and reshaping
- Tensor constructors: `zeros`, `ones`, `eye`, `rand`, `full`, `arange`, `zeros_like`, `new_zeros`
- Datatypes: `float32`, `int64`, `bool`, `float16`
- Casting via `.to()`, `.float()`, `.long()`
- Tensor operations: arithmetic, reduction, broadcasting, and linear algebra
- Implement in `pytorch_basic.py`:
  - `create_sample_tensor`
  - `mutate_tensor`
  - `count_tensor_elements`
  - `create_tensor_of_pi`
  - `multiples_of_ten`

### Part 2 — Neural Network Framework from Scratch with NumPy
- Core layers with cache-based forward/backward passes:
  - `affine_forward/backward`
  - `relu_forward/backward`
  - `sigmoid_forward/backward`
- Loss: `mse_loss`
- Network: `FullyConnectedNet` with arbitrary hidden layers
- Optimization: `sgd_momentum`
- Training: `Solver` with minibatch SGD, learning rate decay, checkpointing, validation monitoring
- Dataset: California Housing regression
- Gradient checking with numerical gradient verification
- Final deliverable: a working multilayer perceptron trained on California Housing with evaluation metrics

### Part 3 — Optimization Methods
- Test functions: Ackley and Beale
- Implement optimization algorithms in PyTorch:
  - Gradient Descent
  - Momentum
  - RMSProp
  - Adam
- Second-order methods using Hessian computation with `torch.autograd.grad(..., create_graph=True)`
- Visualization: contour and 3D surface plots of optimization trajectories
- Hyperparameter exploration with interactive sliders for learning rate, momentum, gamma, epochs, and start position

## Homeworks 2–5 (from syllabus and file structure)

The course assignments are organized around the major deep learning themes in the syllabus. Each homework is a multi-part practical exercise (typically P1–P3) that combines implementation, experiments, and conceptual analysis.

| Homework | Lecture range | Core focus | Key topics |
| --- | --- | --- | --- |
| HW2 | Lectures 8–12 | CNNs, RNNs/LSTMs, and vision understanding | CNN architectures, feature visualization, object/semantic segmentation, detection, recurrent neural networks, LSTM, word embeddings, language modeling |
| HW3 | Lectures 15–17 | LLMs and transformer-based models | Attention mechanisms, transformer architecture, BERT/T5/GPT/ViT, LLM training and inference, state-space models |
| HW4 | Lectures 19–22 | Generative models I | Variational autoencoders (VAEs), GANs, diffusion models, early generative modeling foundations |
| HW5 | Advanced topics | Generative models II and modern representation learning | Advanced diffusion models, self-supervised learning, contrastive learning, CLIP, DALL-E, GNNs, interpretability of deep networks |

### HW2 — CNNs, Vision, and Sequential Models
- Visual feature extraction using convolutional neural networks
- CNN architecture design and common vision backbones
- Visualization methods for learned filters and internal activations
- Image segmentation and object detection pipelines
- Sequence modeling with RNNs and LSTMs
- Word embeddings and neural language modeling

### HW3 — Transformers and Large Language Models
- Attention and self-attention fundamentals
- Transformer encoder/decoder design and training objectives
- Pre-trained language models such as BERT, T5, GPT, and ViT
- LLM training/inference considerations and scaling behavior
- State-space models as modern alternatives to attention-based architectures

### HW4 — Generative Models I
- Probabilistic generative modeling with VAEs
- Adversarial training in GANs
- Diffusion models and their denoising formulation
- Generative modeling as a core deep learning paradigm for image synthesis and representation learning

### HW5 — Advanced Generative and Representation Learning
- Advanced diffusion models and diffusion-based generation techniques
- Self-supervised and contrastive learning paradigms
- CLIP and multimodal alignment between vision and language
- DALL-E-style text-to-image generation ideas
- Graph neural networks for structured data
- Interpretability and understanding of learned deep representations

### Assignment record
- HW1 P1, P2, P3
- HW2 P1, P2, P3
- HW3 P1, P2, P3
- HW4 P1, P2, P3
- HW5 P1, P2, P3

Each homework integrates implementation, experiment design, and conceptual explanation, spanning classical networks, modern transformers, and frontier generative models.

## Notes
The course covered both foundational theory and applied practical work in model development, evaluation, and analysis across a broad set of deep learning paradigms, from classical MLPs to modern transformers, generative models, and foundation-model style training.

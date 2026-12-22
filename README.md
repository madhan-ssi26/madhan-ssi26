<p align="center">
  <img src="assets/header.svg" width="100%" alt="Madhan Raj Gopi Akila: machine learning, computer vision and robot learning">
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/madhan026"><img src="https://img.shields.io/badge/LINKEDIN-madhan026-05d9e8?style=for-the-badge&logo=linkedin&logoColor=05d9e8&labelColor=07020f" alt="LinkedIn"></a>
  <a href="mailto:madhan.ssi26@gmail.com"><img src="https://img.shields.io/badge/EMAIL-madhan.ssi26%40gmail.com-ff2a6d?style=for-the-badge&logo=gmail&logoColor=ff2a6d&labelColor=07020f" alt="Email"></a>
  <img src="https://img.shields.io/badge/BASE-Stuttgart%2C%20Germany-f9f002?style=for-the-badge&labelColor=07020f" alt="Stuttgart, Germany">
  <img src="https://img.shields.io/badge/STATUS-open%20to%20ML%20%2F%20CV%20%2F%20robotics%20roles-9d4edd?style=for-the-badge&labelColor=07020f" alt="Open to ML, computer vision and robotics roles">
</p>

<p align="center">
  <img src="assets/terminal.svg" width="100%" alt="Terminal card. Name: Madhan Raj Gopi Akila. Role: ML, computer vision, robot learning. Study: M.Sc. Computer Science (Autonomous Systems), University of Stuttgart. Previously: ML and CV intern at Mercedes-Benz AG, 2026. Focus: foundation models, 3D perception, policy learning, agents. Open to ML, CV and robotics roles.">
</p>

I am an M.Sc. Computer Science student (Autonomous Systems) at the University of Stuttgart. In 2026 I was a machine learning and computer vision intern at Mercedes-Benz AG, working on industrial anomaly detection, depth estimation and CAD-based 6-DoF inspection. I like projects where the claim is a measurement: a benchmark with a held-out set, seeds, intervals and the failure cases written down.

<p align="center">
  <a href="https://github.com/madhan-ssi26/robo-shiftbench">
    <img src="assets/arm.webp" width="100%" alt="A Franka Panda picking up a cube and placing it on a pad in MuJoCo, rendered with neon lighting and an orbiting camera">
  </a>
  <br>
  <sub>Rendered in MuJoCo with the scene, controller and scripted expert from <a href="https://github.com/madhan-ssi26/robo-shiftbench">robo-shiftbench</a>. The HUD values are read from the simulation.</sub>
</p>

<p align="center"><img src="assets/section-builds.svg" width="100%" alt="01. Selected builds"></p>

<a href="https://github.com/madhan-ssi26/robo-shiftbench"><img src="assets/card-robo-shiftbench.svg" width="100%" alt="robo-shiftbench: 18 policies trained, 15,300 evaluation episodes, flow matching needs 2 sampler steps where diffusion needs 5"></a>

**[robo-shiftbench](https://github.com/madhan-ssi26/robo-shiftbench)** [![CI](https://github.com/madhan-ssi26/robo-shiftbench/actions/workflows/ci.yml/badge.svg)](https://github.com/madhan-ssi26/robo-shiftbench/actions/workflows/ci.yml)
ACT, diffusion and flow matching in one architecture, tested under 16 distribution shifts on a simulated Franka Panda. At equal budget regression is about 10 points ahead, and all three keep about two thirds of their success under shift.

<a href="https://github.com/madhan-ssi26/scene-query-3d"><img src="assets/card-scene-query-3d.svg" width="100%" alt="scene-query-3d: 144 of 144 objects within 5 cm with known camera poses, about 1 cm median error, 24 scenes with ground truth"></a>

**[scene-query-3d](https://github.com/madhan-ssi26/scene-query-3d)** [![CI](https://github.com/madhan-ssi26/scene-query-3d/actions/workflows/ci.yml/badge.svg)](https://github.com/madhan-ssi26/scene-query-3d/actions/workflows/ci.yml)
A text query becomes a 3D position: SAM 3 and Depth Anything 3 build an object map from a few RGB views, and LLM agents query it through an MCP server. Without camera poses, success drops to 77 to 85%.

<a href="https://github.com/madhan-ssi26/fewshot-anomaly"><img src="assets/card-fewshot-anomaly.svg" width="100%" alt="fewshot-anomaly: 91.4 AUPRO from one reference image, 76.2 with CNN features in the same pipeline, 780 benchmark runs on MVTec AD"></a>

**[fewshot-anomaly](https://github.com/madhan-ssi26/fewshot-anomaly)** [![CI](https://github.com/madhan-ssi26/fewshot-anomaly/actions/workflows/ci.yml/badge.svg)](https://github.com/madhan-ssi26/fewshot-anomaly/actions/workflows/ci.yml)
Industrial anomaly detection from one to eight normal images with no training, on frozen DINOv3 features. Exports to a single ONNX file served by FastAPI in Docker.

<a href="https://github.com/madhan-ssi26/dr-transfer-bench"><img src="assets/card-dr-transfer-bench.svg" width="100%" alt="dr-transfer-bench: falls on held-out dynamics drop from 99% to 29%, 2,048 parallel worlds on one GPU, 20 training runs"></a>

**[dr-transfer-bench](https://github.com/madhan-ssi26/dr-transfer-bench)** [![CI](https://github.com/madhan-ssi26/dr-transfer-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/madhan-ssi26/dr-transfer-bench/actions/workflows/ci.yml)
How much domain randomisation a locomotion policy needs: PPO on GPU-parallel MuJoCo Warp, evaluated on held-out dynamics in MuJoCo C. Wide randomisation cuts falls from 99% to 29% and costs about 700 return on the nominal model.

<a href="https://github.com/madhan-ssi26/DreamCheck"><img src="assets/card-dreamcheck.svg" width="100%" alt="DreamCheck: held-out relay passes went from 0 of 20 to 8 of 10 with simulator-assisted run aids, 3 fine-tuned checkpoints, two-arm manipulation in MuJoCo"></a>

**[DreamCheck](https://github.com/madhan-ssi26/DreamCheck)**
Hackathon project: a local workbench that shows where a language-conditioned robot policy fails on two-arm tasks, with a stage-by-stage judge, action traces, LeRobot recording import and A/B comparison of prompts and checkpoints.

<p align="center"><img src="assets/section-stack.svg" width="100%" alt="02. Loaded modules"></p>

<p align="center">
  <img src="assets/techsphere.svg" width="100%" alt="Tech stack. Learning: PyTorch, Transformers, timm, scikit-learn, ONNX Runtime. Vision and 3D: DINOv2 and v3, SAM, Depth Anything, FoundationPose, Open3D. Robotics: MuJoCo and MuJoCo Warp, Isaac Sim, LeRobot, UR3e, BlenderProc. Agents: LLM tool calling, MCP servers, Google ADK. Engineering: Docker, FastAPI, GitHub Actions, uv, pytest, CUDA. Languages: Python, C and C++, SQL, Bash.">
</p>

<p align="center"><img src="assets/section-activity.svg" width="100%" alt="03. Activity grid"></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/madhan-ssi26/madhan-ssi26/output/contrib-3d.svg" width="100%" alt="Contribution calendar as a 3D skyline">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/madhan-ssi26/madhan-ssi26/output/snake.svg" width="100%" alt="Contribution graph animation">
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="End of line"></p>

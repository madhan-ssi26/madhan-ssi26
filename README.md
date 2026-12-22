<p align="center">
  <img src="assets/header.svg" width="100%" alt="Madhan Raj Gopi Akila: machine learning, computer vision and robot learning">
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/madhan026"><img src="https://img.shields.io/badge/LinkedIn-madhan026-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="mailto:madhan.ssi26@gmail.com"><img src="https://img.shields.io/badge/Email-madhan.ssi26%40gmail.com-3fb950?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
  <img src="https://img.shields.io/badge/Stuttgart-Germany-58a6ff?style=for-the-badge" alt="Stuttgart, Germany">
</p>

I am an M.Sc. Computer Science student (Autonomous Systems) at the University of Stuttgart. In 2026
I was a machine learning and computer vision intern at Mercedes-Benz AG, working on industrial
anomaly detection, depth estimation and CAD-based 6-DoF inspection.

I like projects where the claim is a measurement: a benchmark with a held-out set, seeds, intervals
and the failure cases written down. Open to ML, computer vision and robotics roles.

## What I have been building

<p align="center">
  <a href="https://github.com/madhan-ssi26/robo-shiftbench">
    <img src="https://raw.githubusercontent.com/madhan-ssi26/robo-shiftbench/main/results/demo.gif" width="100%" alt="A flow-matching robot policy on the same scene as trained, with distractor objects, and with a darker table">
  </a>
  <br>
  <sub>One imitation policy, one scene, three conditions: as trained, with distractors, with a darker table. From <a href="https://github.com/madhan-ssi26/robo-shiftbench">robo-shiftbench</a>.</sub>
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/madhan-ssi26/robo-shiftbench">robo-shiftbench</a></h3>
      <a href="https://github.com/madhan-ssi26/robo-shiftbench/actions/workflows/ci.yml"><img src="https://github.com/madhan-ssi26/robo-shiftbench/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
      <p>Does the training objective of a robot policy change how it fails? ACT, diffusion and flow matching in one architecture, tested under 16 distribution shifts on a simulated Franka Panda.</p>
      <p><b>Measured:</b> 18 policies, 15,300 evaluation episodes. Regression (ACT) is about 10 points ahead at equal budget; flow matching matches diffusion with 2 sampler steps instead of 5.</p>
      <a href="https://github.com/madhan-ssi26/robo-shiftbench"><img src="https://raw.githubusercontent.com/madhan-ssi26/robo-shiftbench/main/results/shift_success.png" width="100%" alt="Success rate of each objective under each shift"></a>
      <p><sub>PyTorch, MuJoCo, imitation learning</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/madhan-ssi26/scene-query-3d">scene-query-3d</a></h3>
      <a href="https://github.com/madhan-ssi26/scene-query-3d/actions/workflows/ci.yml"><img src="https://github.com/madhan-ssi26/scene-query-3d/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
      <p>Ask where something is, get a 3D position. SAM 3 and Depth Anything 3 turn a few RGB views into an object map that LLM agents query through an MCP server.</p>
      <p><b>Measured:</b> 24 scenes with exact ground truth. With known camera poses, 144 of 144 objects within 5 cm (median about 1 cm); 77 to 85% without poses.</p>
      <a href="https://github.com/madhan-ssi26/scene-query-3d"><img src="https://raw.githubusercontent.com/madhan-ssi26/scene-query-3d/main/results/example.png" width="100%" alt="Text-queried detections and the fused 3D map against ground truth"></a>
      <p><sub>SAM 3, Depth Anything 3, MCP, 3D vision</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/madhan-ssi26/fewshot-anomaly">fewshot-anomaly</a></h3>
      <a href="https://github.com/madhan-ssi26/fewshot-anomaly/actions/workflows/ci.yml"><img src="https://github.com/madhan-ssi26/fewshot-anomaly/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
      <p>Industrial anomaly detection from one to eight normal images, with no training, on frozen DINOv3 features. Ships as a single ONNX file behind a FastAPI service in Docker.</p>
      <p><b>Measured:</b> 780 runs on MVTec AD. One reference image gives 91.4 AUPRO, against 76.2 for WideResNet-50 features in the same pipeline.</p>
      <a href="https://github.com/madhan-ssi26/fewshot-anomaly"><img src="https://raw.githubusercontent.com/madhan-ssi26/fewshot-anomaly/main/results/qualitative.png" width="100%" alt="Anomaly maps from a single reference image"></a>
      <p><sub>DINOv3, ONNX Runtime, FastAPI, Docker</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/madhan-ssi26/dr-transfer-bench">dr-transfer-bench</a></h3>
      <a href="https://github.com/madhan-ssi26/dr-transfer-bench/actions/workflows/ci.yml"><img src="https://github.com/madhan-ssi26/dr-transfer-bench/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
      <p>How much domain randomisation does a policy need, and what does it cost? PPO on 2,048 GPU-parallel MuJoCo Warp worlds, evaluated on held-out dynamics in MuJoCo C.</p>
      <p><b>Measured:</b> 20 Hopper runs. Falls on held-out dynamics drop from 99% to 29% as the randomisation widens, at a cost of about 700 return on the nominal model.</p>
      <a href="https://github.com/madhan-ssi26/dr-transfer-bench"><img src="https://raw.githubusercontent.com/madhan-ssi26/dr-transfer-bench/main/results/hopper/sweeps.png" width="100%" alt="Return when one physical parameter changes at test time"></a>
      <p><sub>MuJoCo Warp, PPO, sim-to-sim transfer</sub></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <h3><a href="https://github.com/madhan-ssi26/DreamCheck">DreamCheck</a></h3>
      <p>Hackathon project: a local workbench that shows where a language-conditioned robot policy fails on two-arm tasks in MuJoCo, with a stage-by-stage judge, action traces, LeRobot recording import and A/B comparison of prompts and checkpoints.</p>
      <p><b>Measured:</b> a relay fine-tune that scored 0 of 20 on held-out layouts passed 8 of 10 with a stage gate and faster plan playback at inference (simulator-assisted, no retraining).</p>
      <p><sub>MuJoCo, LeRobot, policy fine-tuning</sub></p>
    </td>
  </tr>
</table>

## How these are built

- Every number in a README comes from a script in the repository and can be regenerated.
- Each repository has a locked environment, unit tests and CI on a clean machine. Simulators and metrics are checked against an independent reference before anything is trained.
- Results that went against the hypothesis are reported, along with what was not run.

## Toolbox

**Languages:** Python, C/C++, SQL, Bash<br>
**Learning:** PyTorch, Hugging Face Transformers, timm, scikit-learn, ONNX Runtime<br>
**Vision and 3D:** DINOv2/v3, SAM, Depth Anything, FoundationPose, Open3D, OpenCV, COLMAP<br>
**Robotics:** MuJoCo and MuJoCo Warp, Isaac Sim, LeRobot, UR3e (URScript, RTDE), BlenderProc<br>
**Agents:** LLM tool calling, Model Context Protocol servers, Google ADK<br>
**Engineering:** Docker, FastAPI, GitHub Actions, uv, pytest, Linux, CUDA

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/madhan-ssi26/madhan-ssi26/output/snake-dark.svg">
    <img src="https://raw.githubusercontent.com/madhan-ssi26/madhan-ssi26/output/snake.svg" width="100%" alt="Contribution graph animation">
  </picture>
</p>

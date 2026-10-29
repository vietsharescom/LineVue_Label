# Bản chữ — đề bài dự án (James, 16/09/2026) + slide kickoff

Claude trích chữ nguyên văn (python-docx / python-pptx, 2026-10-27, #2028) từ hai tệp cùng thư mục — **tệp gốc mới là nguồn**; bản này chỉ để đọc / tìm. Chép từ `D:\Auto_Label\Ref\document from Jame\` (Andy #2028 "đúng" — đồng ý đưa vào source LVL). Ảnh: không có (docx 0 hình).

## A. `20260916_cv_auto_labeling_tool_scope.docx`

### Project Scope – AI-Assisted Auto-Labeling Tool

**Background**
Creating high-quality training data is one of the most time-consuming parts of computer vision development.
For tasks such as object detection and segmentation, large amounts of manual work may be required to:
- Identify objects or defects
- Draw bounding boxes
- Create segmentation masks
- Review uncertain examples
- Maintain consistent labels across the dataset

This becomes particularly difficult when only a small number of examples are available or when the target condition is visually complex.
At the same time, recent Vision-Language Models, foundation vision models, segmentation models, and generative AI tools may provide new ways to reduce this manual effort.

**Project Goal**
The goal of this project is to research and develop an AI-assisted workflow for creating computer vision training data.
The system should investigate how a small amount of human-provided information can be used to help generate additional labeled data.
Possible inputs may include:
- A description of the target object or condition
- A small number of example images
- A small number of manually labeled examples
- Images that require labeling

The desired output may include:
- Classification labels
- Bounding boxes
- Segmentation masks
- Other useful computer vision annotations

The required output should depend on the type of model that will eventually be trained.

**Research Direction**
The methodology is intentionally not fixed.
Students should research different approaches and determine which methods are most suitable.
Possible areas to investigate include:
- Vision-Language Models
- Zero-shot image understanding
- Few-shot image understanding
- Open-vocabulary detection
- Foundation segmentation models
- Prompt-based localization
- Image embeddings and similarity search
- Human-in-the-loop annotation
- Active learning
- Model fine-tuning
- Specialized smaller computer vision models
- Other relevant approaches identified through research

One important question is whether the system can work with very little manually labeled data.
For example:
Can a model understand a target condition from a description and several examples, and then help label new images?

**Real-Image Auto-Labeling**
One part of the project will investigate auto-labeling existing real images.
Possible workflows may include:
Description only → Model understanding → Suggested label
or:
Description + example images → Model understanding → Suggested label
or:
Description + labeled examples → Localization → Segmentation → Suggested annotation
The project should compare zero-shot and few-shot approaches and investigate how performance changes when more examples are provided.

**2D Synthetic Data Generation**
The second major part of the project is to investigate 2D generative data.
When only a small number of real examples exist, generative AI may potentially be used to create additional image variations.
A possible workflow is:
Real Image / Example → Generative AI or Image Editing → New Image Variation → Auto-Labeling → Training Data
The objective is not simply to generate visually realistic images.
The project should determine whether generated images are actually useful for downstream computer vision development.
Possible areas of investigation include:
- Editing real images rather than generating scenes entirely from scratch
- Generating different visual variations
- Introducing controlled changes
- Automatically labeling generated images
- Comparing generated and real examples
- Evaluating whether synthetic data improves the final CV model

**Human-in-the-Loop Workflow**
The final system does not need to be completely automatic.
A practical workflow may allow the AI to generate a proposed label and then allow a human to:
- Accept
- Edit
- Reject
- Mark as uncertain

The purpose is to reduce the amount of manual work rather than completely remove human review.
A useful system may therefore be one where humans spend most of their time verifying labels instead of creating labels from scratch.

**Evaluation**
The project should evaluate both technical performance and practical usefulness.
Possible measurements include:
- *Label Quality:* Classification accuracy · Precision / Recall · Bounding-box IoU · Segmentation IoU · Dice score
- *Human Effort:* Time required per image · Percentage of labels accepted directly · Percentage requiring editing · Percentage rejected · Reduction in total manual annotation effort
- *Cost and Performance:* API cost · Processing time · GPU usage · Cost per image · Estimated cost for larger datasets
- *Downstream Model Performance:* The final question is not only: Is the generated annotation accurate? It is also: Can a useful computer vision model be trained from the resulting data?

**Expected Outcome**
The expected outcome is a research-backed auto-labeling workflow and prototype.
The project should help answer:
Given only a small number of examples, what is the most practical and cost-effective way to create additional high-quality computer vision training data?
The project will also provide the team with practical experience in:
- Vision-Language Models
- Few-shot / zero-shot computer vision
- Automatic annotation
- Human-in-the-loop AI
- 2D synthetic data generation
- Evaluation of generated data

The methodology should remain flexible so that the workflow can later be applied to different computer vision problems.
Dataset available online example:
https://arxiv.org/html/2409.20353v1
Having Ground truth already, can use that to do evaluation

## B. `auto_labeling_student_kickoff.pptx` (8 slide)
1. **PROJECT 1 — AI-Assisted Auto-Labeling & 2D Synthetic Data.** Project kickoff • research, prototype, and evaluation plan · Kickoff deck · Prepared for student team · James • Student Project Kickoff
2. **Quick intro — Who I am:** James/HoYin · AI / ML team · Hoyin.CHUI@kinectrics.com · 365 386 6012
3. **How we will work together — Communication & project management:** Main communication: Email + Microsoft Teams. Discord is optional only if available to everyone, so we will not rely on it. · Project management: Use GitHub Issues + GitHub Project board for tasks, ownership, progress, and decisions. · Student representative: Select one student as the representative to help coordinate agenda, notes, and regular meetings. · Meeting cadence: Two meetings per week: one planning/research discussion and one progress/technical check-in. · Meeting notes: Notes, actions, and decisions should be recorded in the repo under docs/meeting_notes. · Google drive
4. **Why this project exists — Background:** Creating high-quality labels is often the bottleneck in computer vision. · Manual boxes and segmentation masks are slow and inconsistent. · Some targets have very limited examples. · Complex visual conditions make labeling harder. · Generated data may help — but only if it improves real model performance. · Manual work → AI proposal → Human review · Goal: label faster, not blindly automate everything.
5. **What the tool might do — Concept:** Description / Examples → Model proposes region → Box or mask output → Human review → Training dataset · The final workflow is not fixed. Your job is to research, test, and design what makes sense. · Inputs: Text description, raw examples, manually labeled examples, unlabeled images. · Outputs: Class labels, bounding boxes, segmentation masks, or other training labels. · Review: Accept, edit, reject, or mark uncertain before adding to training data.
6. **Research topics to explore (Not limited to these):** Vision-language models — Can a model understand a target from text + images? · Zero / few-shot labeling — How much example data is needed before automation is useful? · Segmentation models — Can rough localization become useful masks? · 2D image generation — Can generated or edited images improve a real CV model? · Human-in-the-loop design — What should users verify, edit, or reject? · Cost / performance — Which approach is accurate enough, fast enough, and affordable? · Bring your own ideas too — the methodology is intentionally open.
7. **Task before next meeting — Tuesday, Sept 22:** Next proposed meeting: Tuesday, Sept 22, 2026 — time TBD · Research the topics assigned to this project. · Come up with a proposed design or workflow for the tool. · List possible models, libraries, APIs, datasets/resources, and compute requirements. · Identify risks, assumptions, and what should be tested first. · Prepare a short 5-minute update per person or sub-team. · Bring evidence: papers, GitHub repos, tool docs, quick tests, sketches, or comparison tables. · Research → Design → Test plan
8. **Code and experiment guidelines — Working standard:** Python mainly · each preson have a branch · use folder to split things · documentation

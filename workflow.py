
from groq import Groq
import time


SYSTEM_PROMPT = """
You are an expert educational designer,
academic teacher and AI learning assistant.

Your responsibility is to create accurate,
personalized and practical learning materials.

Follow the learner profile carefully.
Use the requested language and knowledge level.
Avoid unsupported claims and fabricated references.
"""


def call_groq(client, model, prompt, max_tokens=2500):

    for attempt in range(3):

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=max_tokens
            )

            answer = response.choices[0].message.content

            if not answer or not answer.strip():
                raise ValueError("Empty AI response received.")

            return answer.strip()

        except Exception:

            if attempt == 2:
                raise

            time.sleep(2 ** attempt)


def create_prompt(stage, profile, context):

    subject = profile["subject"]
    level = profile["level"]
    duration = profile["duration"]
    hours = profile["study_hours"]
    goal = profile["goal"]
    language = profile["language"]
    sections = ", ".join(profile["sections"])

    base = f"""
LEARNER PROFILE

Subject: {subject}
Knowledge Level: {level}
Duration: {duration}
Study Hours Per Day: {hours}
Learning Goal: {goal}
Language: {language}
Required Sections: {sections}
"""

    if stage == "Planning":

        return base + """
TASK: PLANNING AGENT

Design a personalized learning roadmap.

Include:
1. Learning objectives
2. Prerequisites
3. Topic sequence
4. Modules and lessons
5. Time allocation
6. Weekly study schedule
7. Practical milestones
8. Expected learning outcomes

Do not generate detailed lesson notes yet.
"""

    elif stage == "Content Generation":

        return base + f"""
TASK: CONTENT GENERATION AGENT

Approved learning plan:
{context["Planning"]}

Develop comprehensive learning material.

Include:
1. Detailed explanations
2. Examples
3. Important terminology
4. Formulas and calculations where relevant
5. Practical exercises
6. Lessons arranged in logical order

Follow the requested sections and learner level.
"""

    elif stage == "Assessment":

        return base + f"""
TASK: ASSESSMENT AGENT

Learning plan:
{context["Planning"]}

Study material:
{context["Content Generation"]}

Prepare:
1. Multiple-choice questions
2. Short-answer questions
3. Long-answer questions
4. Practical assignments
5. Answer key with explanations
6. Marking criteria

Test the learning objectives covered in the material.
"""

    elif stage == "Review":

        return base + f"""
TASK: QUALITY REVIEW AGENT

Review the following outputs.

PLANNING:
{context["Planning"]}

CONTENT:
{context["Content Generation"]}

ASSESSMENT:
{context["Assessment"]}

Check:
1. Accuracy and clarity
2. Missing topics
3. Duplicate content
4. Learning objective alignment
5. Assessment quality
6. Study timetable realism
7. Technical errors

Provide specific corrections and improvements.
Do not claim external verification.
"""

    elif stage == "Refinement":

        return base + f"""
TASK: FINAL REFINEMENT AGENT

PLANNING:
{context["Planning"]}

CONTENT:
{context["Content Generation"]}

ASSESSMENT:
{context["Assessment"]}

QUALITY REVIEW:
{context["Review"]}

Create the final polished study pack.

Include:
1. Title and learner profile
2. Learning objectives
3. Complete study roadmap
4. Detailed learning notes
5. Definitions and examples
6. Formulas where relevant
7. Practical exercises
8. Assessment questions
9. Answer key
10. Revision checklist
11. Recommended next steps

Correct the issues identified in the review.
Follow the requested sections and language.
Use well-structured Markdown.
"""


def run_study_workflow(
    api_key,
    model,
    profile,
    progress_callback=None
):

    client = Groq(api_key=api_key)

    stages = [
        "Planning",
        "Content Generation",
        "Assessment",
        "Review",
        "Refinement"
    ]

    context = {}
    outputs = {}

    total = len(stages)

    for index, stage in enumerate(stages):

        percentage = int((index / total) * 100)

        if progress_callback:
            progress_callback(
                f"Running {stage} Agent...",
                percentage
            )

        prompt = create_prompt(
            stage,
            profile,
            context
        )

        try:

            output = call_groq(
                client,
                model,
                prompt
            )

            context[stage] = output

            display_name = (
                "Final Study Pack"
                if stage == "Refinement"
                else stage
            )

            outputs[display_name] = output

        except Exception as error:

            raise RuntimeError(
                f"{stage} stage failed: {error}. "
                "Completed stage outputs are retained in this workflow's context."
            ) from error

    if progress_callback:
        progress_callback("Workflow completed!", 100)

    return {
        "stages": outputs,
        "final_pack": context["Refinement"]
    }

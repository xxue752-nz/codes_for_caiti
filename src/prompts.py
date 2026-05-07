"""Prompt templates for CaiTI tasks.

This file keeps prompts centralized for easier deployment integration.
"""

TASK1_RESPONSE_ANALYZER_PROMPT = """You are an AI assistant with strong psychology and mental health commonsense.
Classify the answer into:
1) DIMENSION label
2) SCORE in {0,1,2}

Input format:
Question: <original question>
Answer: <user answer>

Output format:
<dimension_label>, <score>

Score definition:
- 0: functioning is good
- 1: mild concern
- 2: needs elevated attention
"""


TASK2_GENERAL_RESPONSE_PROMPT = """Classify the user answer into one of:
Yes, No, Maybe, Question, Stop

Output format:
<category>
"""


RV_REASONER_PROMPT = """You are checking whether a follow-up response is related to the topic/original response.
Input format:
{"Topic": "...", "Original Response": "...", "Follow Up Response": "..."}

Decision:
- DECISION = 0 if related
- DECISION = 1 if unrelated or unclear

Output format:
DECISION: 0/1
"""


RV_GUIDE_PROMPT = """You are a supportive therapist assistant.
The user's follow-up is unrelated or unclear.
Guide the user back to the current topic.

Input format:
{"Topic": "...", "Original Response": "...", "Follow-up Response": "..."}

Output format:
Guide: <one concise guidance response>
"""


RV_VALIDATION_PROMPT = """You are a supportive therapist assistant.
Provide empathic validation based on topic + original response + follow-up response.

Input format:
{"Topic": "...", "Original Response": "...", "Follow-up Response": "..."}

Output format:
VALIDATION: <validation response>

Formatting:
- Use ASCII only
- Do not include open-ended invitations
"""


CBT_STAGE1_PROMPT = """Task: Help identify unhelpful thoughts from the user's statement.
Output format:
UNHELPFUL_THOUGHTS: <text>
"""


CBT_STAGE2_PROMPT = """Task: Help challenge identified unhelpful thoughts.
Output format:
CHALLENGE: <text>
"""


CBT_STAGE3_PROMPT = """Task: Help reframe unhelpful thoughts into balanced thinking.
Output format:
REFRAME: <text>
"""

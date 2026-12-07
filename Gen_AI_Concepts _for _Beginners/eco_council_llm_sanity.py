import tiktoken 
import math #used to approximate Number of token to a whole number
#Safety Block respondible for prompt

safety_block="""You must provide factual and accurate information based only on the
details supplied in the prompt. Do not invent sponsors, funding amounts,
partnerships, event outcomes, or commitments. If essential information
is missing or cannot be verified, clearly state that it is unavailable
and refuse to fabricate details. Maintain a professional and respectful
tone throughout the response."""

# Email Body
email_body="""Subject: Thank You for Supporting Our Tree-Planting Drive

Dear GreenLeaf Motors Team,

On behalf of our college Eco-Council, we sincerely thank GreenLeaf
Motors for funding our tree-planting drive scheduled for 15 January
2027 in Pune, Maharashtra. Your contribution will help us organize
the plantation activities, arrange essential supplies, and encourage
environmental awareness among students.

Our student volunteers are excited to participate in this initiative.
They will work together to plant saplings and promote responsible
environmental practices within the local community. Your support
demonstrates the importance of collaboration between organizations
and educational institutions in creating a greener future.

We truly appreciate your generosity and commitment to environmental
sustainability. We look forward to sharing the outcomes of this
initiative with your team.

Warm regards,
Eco-Council
College Student Committee"""

# follow up instruction
follow_up_instruction =(
    "Suggest a professional and engaging email subject line "
    "that contains fewer than 60 characters."
)  

# Full Prompt
full_prompt=(
    safety_block
    + "\n\n--- EMAIL BODY ---\n\n"
    + email_body
    + "\n\n--- FOLLOW-UP INSTRUCTION ---\n\n"
    + follow_up_instruction
)
print(full_prompt)

#Printing length of safety words,emailWords, followup Scentece

print("Safety words:", len(safety_block.split()))
print("Email words:", len(email_body.split()))
print("Follow-up sentences:", follow_up_instruction.count("."))

#PERFORMING TOKENization of prompt with backup model
try:
  encoder =  tiktoken.encoding_for_model("gpt-4")
except KeyError:
  encoder= tiktoken.get_encoding("cl100k_base")
  print("Used fallback encoding: cl100k_base")
prompt_tokens = len(encoder.encode(full_prompt))
print(f"Prompt token (tiktokens): {prompt_tokens}")


#Completion budget estimate (rule of thumb)
completion_words=220
completion_tokens_est=completion_words/0.75 #number of tokens = words/0.75
print(f"Estimated completion tokens (rule of thumb): {completion_tokens_est}")


#define conext Limit
CONTEXT_LIMIT=4096
total_tokens=math.ceil(prompt_tokens+completion_tokens_est)
fits=False
if(total_tokens<=CONTEXT_LIMIT):
  fits=True
print(f"Total tokens needed (rounded-up completion): {total_tokens}")
print(f"Fits in 4096 window? : {fits}")

  
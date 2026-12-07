CONTEXT_LIMIT=4096
total_tokens=math.ceil(prompt_tokens+completion_tokens_est)
fits=False
if(total_tokens<=CONTEXT_LIMIT):
  fits=True
print(f"Total tokens needed (rounded-up completion): {total_tokens}")
print(f"Fits in 4096 window? : {fits}")
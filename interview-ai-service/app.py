import asyncio
import gradio as gr
import spaces
from routers.transcription import transcribe_audio
from routers.evaluation import evaluate_answer, EvaluationRequest
from routers.recommendations import recommend_learning
from routers.interview import generate_questions


def _run_async(coro):
    """Run an async FastAPI route handler to completion from a sync Gradio worker.

    Gradio invokes these `fn` callbacks on a worker thread that has no running
    event loop, so a fresh loop via ``asyncio.run`` is safe here.
    """
    return asyncio.run(coro)


def _to_dict(result):
    """Serialize a Pydantic response model (v2) into a JSON-serializable dict."""
    if hasattr(result, "model_dump"):
        return result.model_dump()
    if hasattr(result, "dict"):
        return result.dict()
    return result

# We must use pure Gradio for ZeroGPU. 
# HF's Gradio runner ONLY exposes Gradio APIs (not raw FastAPI routes).

# We will wrap our existing core functions in Gradio-friendly wrappers if needed,
# but the services already return JSON-serializable dictionaries!

@spaces.GPU
def gpu_transcribe(audio_file):
    # audio_file is the filepath from Gradio
    if not audio_file:
        return {"error": "No audio provided"}
    import os
    with open(audio_file, "rb") as f:
        audio_bytes = f.read()
    # Call our existing service logic
    from services.whisper_service import transcribe_audio as _transcribe
    try:
        return _transcribe(audio_bytes)
    except Exception as e:
        return {"error": str(e)}

with gr.Blocks() as demo:
    gr.Markdown("# SkillsSphere AI Interview Service")
    gr.Markdown("This service provides AI capabilities for the SkillsSphere Interview platform.")
    
    # 1. Transcribe Endpoint
    # Inputs: Audio file (filepath). Outputs: JSON dict.
    audio_input = gr.Audio(type="filepath")
    transcribe_output = gr.JSON()
    t_btn = gr.Button("Transcribe")
    t_btn.click(fn=gpu_transcribe, inputs=audio_input, outputs=transcribe_output, api_name="transcribe")
    
    # 2. Evaluate Endpoint
    # Inputs: transcript (str), expected_answer (str), expected_concepts (list of str)
    def api_evaluate(transcript, expected_answer, expected_concepts):
        try:
            request = EvaluationRequest(
                transcript=transcript or "",
                expectedAnswer=expected_answer or "",
                expectedConcepts=expected_concepts or [],
            )
            result = _run_async(evaluate_answer(request))
            return _to_dict(result)
        except Exception as e:
            return {"error": str(e)}
            
    eval_in_1 = gr.Textbox(label="Transcript")
    eval_in_2 = gr.Textbox(label="Expected Answer")
    eval_in_3 = gr.JSON(label="Expected Concepts")
    eval_out = gr.JSON()
    e_btn = gr.Button("Evaluate")
    e_btn.click(fn=api_evaluate, inputs=[eval_in_1, eval_in_2, eval_in_3], outputs=eval_out, api_name="evaluate")
    
    # 3. Recommend Learning Endpoint
    def api_recommend(weak_concepts, topic):
        try:
            return recommend_learning(weak_concepts, topic)
        except Exception as e:
            return {"error": str(e)}
            
    rec_in_1 = gr.JSON(label="Weak Concepts")
    rec_in_2 = gr.Textbox(label="Topic")
    rec_out = gr.JSON()
    r_btn = gr.Button("Recommend")
    r_btn.click(fn=api_recommend, inputs=[rec_in_1, rec_in_2], outputs=rec_out, api_name="recommend-learning")
    
    # 4. Generate Questions Endpoint
    def api_generate(topic, difficulty, previously_asked):
        try:
            return generate_questions(topic, difficulty, previously_asked)
        except Exception as e:
            return {"error": str(e)}
            
    gen_in_1 = gr.Textbox(label="Topic")
    gen_in_2 = gr.Textbox(label="Difficulty")
    gen_in_3 = gr.JSON(label="Previously Asked")
    gen_out = gr.JSON()
    g_btn = gr.Button("Generate")
    g_btn.click(fn=api_generate, inputs=[gen_in_1, gen_in_2, gen_in_3], outputs=gen_out, api_name="generate-questions")

demo.launch()


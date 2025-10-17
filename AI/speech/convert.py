from faster_whisper import convert

# Path to local or HF model
hf_model_path = "model-large-v3/faster-whisper-large-v3"  # folder containing model weights
output_path = "converted-model"

# Convert the model
convert(
    model_path=hf_model_path,
    output_dir=output_path,
    device="cpu",        # "cpu" or "cuda"
    compute_type="int16" # or int8, int8_float16
)

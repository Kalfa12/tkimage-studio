import urllib.request
import urllib.error
import json
import base64
import io


class LLMClient:
    """Client pour communiquer avec un LLM local (LM Studio, etc.)."""

    def __init__(self, endpoint="http://172.20.10.5:1234/v1/chat/completions",
                 model="qwen/qwen3-vl-4b"):
        self.endpoint = endpoint
        self.model = model
        self.system_prompt = (
            "You are an expert AI assistant specializing in image processing, computer vision, and Python's Pillow (PIL) library. "
            "You help students analyze images and write code to manipulate them. "
            "IMPORTANT: You MUST write all your final responses to the user entirely in French. "
            "If asked for code, provide valid, clean Python code."
        )

    def generate_response(self, user_prompt, pil_image=None):
        """Envoie un prompt au LLM. Si pil_image est fourni, l'image est
        encodée en base64 et envoyée au modèle vision."""

        if pil_image:
            # Encode image to base64
            buffer = io.BytesIO()
            img_format = "PNG"
            if pil_image.mode == "RGBA":
                pil_image = pil_image.convert("RGB")
            pil_image.save(buffer, format="JPEG", quality=85)
            b64_data = base64.b64encode(buffer.getvalue()).decode("utf-8")

            # Multimodal message format (OpenAI-compatible vision API)
            user_content = [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{b64_data}"
                    }
                },
                {
                    "type": "text",
                    "text": user_prompt
                }
            ]
        else:
            user_content = user_prompt

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_content}
            ],
            "temperature": 0.3,
            "max_tokens": 2000
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=data,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]

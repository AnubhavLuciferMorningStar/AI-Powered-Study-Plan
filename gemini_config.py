from google.genai import Client

client = Client(api_key="Gemini_API_Key")

def generate_topics(subject: str) -> str:
    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=f"""
            Create a structured study plan for {subject}.
            Include:
            - Important topics
            - Difficulty order
            - Revision tips
            Use bullet points.
            """
        )
        return response.text
    except Exception as e:
        print(f"[Error] Gemini failed for {subject}: {e}")
        return f"No AI content available for {subject}"

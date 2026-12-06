
import os
import re
import uuid
import io
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from groq import Groq

from database import create_ticket

load_dotenv()


class SahulatAgent:

    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.tools_used = []

        self.required = [
            "bookings.csv",
            "customers.csv",
            "providers.csv",
            "provider_availability.csv",
            "reviews.csv",
            "services.csv",
            "sahulat_policies_faq.md"
        ]

    # ---------------- LOAD DATA ----------------

    def _load_csv(self, name):

        path = self.data_dir / name

        if not path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: data/{name}"
            )

        return pd.read_csv(path, dtype=str).fillna("")

    # ---------------- POLICY SEARCH ----------------

    def search_policy(self, query):

        path = self.data_dir / "sahulat_policies_faq.md"

        if not path.exists():
            return "Policy file is missing. Please contact human support."

        content = path.read_text(encoding="utf-8")

        terms = [
            word.lower()
            for word in re.findall(r"[a-zA-Z]{4,}", query)
        ]

        sections = re.split(r"(?=^## )", content, flags=re.M)

        scored = []

        for section in sections:
            score = sum(
                section.lower().count(term)
                for term in terms
            )

            if score:
                scored.append((score, section.strip()))

        scored.sort(reverse=True, key=lambda x: x[0])

        self.tools_used.append({
            "tool": "search_policy",
            "status": "success"
        })

        if scored:
            return "\n\n".join(
                section for _, section in scored[:3]
            )

        return "No directly matching policy section was found in the official policy file."

    # ---------------- BOOKING LOOKUP ----------------

    def lookup_booking(self, booking_id):

        df = self._load_csv("bookings.csv")

        booking_id = str(booking_id).strip().upper()

        match = df[
            df["booking_id"].astype(str).str.strip().str.upper()
            == booking_id
        ]

        self.tools_used.append({
            "tool": "lookup_booking",
            "status": "success" if not match.empty else "not_found"
        })

        if match.empty:
            return None

        row = match.iloc[0].to_dict()

        services = self._load_csv("services.csv")
        customers = self._load_csv("customers.csv")
        providers = self._load_csv("providers.csv")

        service = services[
            services["service_id"].astype(str).str.strip()
            == row.get("service_id", "").strip()
        ]

        customer = customers[
            customers["customer_id"].astype(str).str.strip()
            == row.get("customer_id", "").strip()
        ]

        provider = providers[
            providers["provider_id"].astype(str).str.strip()
            == row.get("provider_id", "").strip()
        ]

        row["service_name"] = (
            service.iloc[0]["service_name"]
            if not service.empty else "Not available"
        )

        row["customer_name"] = (
            customer.iloc[0]["full_name"]
            if not customer.empty else "Not available"
        )

        row["provider_name"] = (
            provider.iloc[0]["provider_name"]
            if not provider.empty else "Not available"
        )

        return row

    # ---------------- PROVIDER RATING ----------------

    def provider_rating(self, provider_id):

        bookings = self._load_csv("bookings.csv")
        reviews = self._load_csv("reviews.csv")

        joined = reviews.merge(
            bookings[["booking_id", "provider_id"]],
            on="booking_id",
            how="left"
        )

        selected = joined[
            joined["provider_id"].astype(str).str.strip()
            == str(provider_id).strip()
        ]

        self.tools_used.append({
            "tool": "provider_rating",
            "status": "success"
        })

        if selected.empty:
            return {
                "provider_id": provider_id,
                "average_rating": None,
                "review_count": 0
            }

        ratings = pd.to_numeric(
            selected["rating"],
            errors="coerce"
        ).dropna()

        return {
            "provider_id": provider_id,
            "average_rating": (
                round(float(ratings.mean()), 2)
                if len(ratings) else None
            ),
            "review_count": int(len(ratings))
        }

    # ---------------- CREATE SUPPORT TICKET ----------------

    def create_support_ticket(
        self,
        summary,
        priority="Medium",
        customer_id=None
    ):

        ticket_id = "SH-" + uuid.uuid4().hex[:8].upper()

        create_ticket(
            ticket_id,
            priority,
            summary[:500],
            customer_id
        )

        self.tools_used.append({
            "tool": "create_ticket",
            "status": "created",
            "ticket_id": ticket_id
        })

        return ticket_id

    # ---------------- REVIEW ANALYSIS ----------------

    def analyze_review(self, review):

        text = review.lower()

        negative = [
            "bad", "poor", "worst", "late",
            "rude", "not good", "terrible",
            "بہت برا", "خراب"
        ]

        positive = [
            "good", "great", "excellent",
            "amazing", "nice", "بہترین", "اچھا"
        ]

        sentiment = (
            "Negative"
            if any(x in text for x in negative)
            else (
                "Positive"
                if any(x in text for x in positive)
                else "Neutral"
            )
        )

        category = (
            "Timeliness"
            if any(x in text for x in ["late", "delay", "وقت"])
            else (
                "Service quality"
                if any(x in text for x in [
                    "quality", "work", "good", "bad"
                ])
                else "General"
            )
        )

        self.tools_used.append({
            "tool": "analyze_review",
            "status": "success"
        })

        return {
            "sentiment": sentiment,
            "category": category
        }

    # ---------------- MAIN AI HANDLER ----------------

    def handle(self, message, customer_id=None, language=None):

        self.tools_used = []

        if not message or not message.strip():
            return {
                "response": "Please type or say your question so I can help.",
                "tools": []
            }

        low = message.lower()

        booking_match = re.search(
            r"\b(B\d{6})\b",
            message,
            re.I
        )

        context = []
        needs_ticket = False

        # POLICY SEARCH
        if any(k in low for k in [
            "refund", "cancel", "cancellation",
            "payment", "policy", "reschedule",
            "قیمت", "واپس"
        ]):

            context.append(
                "OFFICIAL POLICY:\n" +
                self.search_policy(message)
            )

        # BOOKING LOOKUP
        if "booking" in low or "book" in low or booking_match:

            if booking_match:

                booking = self.lookup_booking(
                    booking_match.group(1)
                )

                context.append(
                    "BOOKING LOOKUP:\n" +
                    (
                        str(booking)
                        if booking else "Booking ID not found in dataset."
                    )
                )

                if not booking:
                    needs_ticket = True

            else:

                context.append(
                    "No booking ID was supplied. Ask the customer for their booking ID."
                )

        # PROVIDER RATING
        if "provider" in low and any(
            k in low for k in ["rating", "review", "average"]
        ):

            id_match = re.search(
                r"\b(?:provider[_ -]?id\s*)?(P\d+)\b",
                message,
                re.I
            )

            if id_match:

                context.append(
                    "PROVIDER RATING:\n" +
                    str(self.provider_rating(id_match.group(1)))
                )

        # REVIEW ANALYSIS
        if any(k in low for k in [
            "review:", "my review",
            "review is", "feedback:"
        ]):

            review_text = message.split(":", 1)[-1].strip()

            result = self.analyze_review(review_text)

            context.append(
                "REVIEW ANALYSIS:\n" + str(result)
            )

            if result["sentiment"] == "Negative":
                needs_ticket = True

        # COMPLAINT DETECTION
        if any(k in low for k in [
            "complaint", "not arrived",
            "did not arrive", "incomplete",
            "charged extra", "unsafe", "harass"
        ]):
            needs_ticket = True

        # CREATE TICKET
        ticket_id = None

        if needs_ticket:

            priority = (
                "High"
                if any(k in low for k in [
                    "unsafe", "harass", "not arrived"
                ])
                else "Medium"
            )

            ticket_id = self.create_support_ticket(
                message,
                priority,
                customer_id
            )

        # GROQ AI RESPONSE
        api_key = os.getenv("GROQ_API_KEY", "").strip()

        if api_key:

            try:

                client = Groq(api_key=api_key)

                language_instruction = {
                    "english": "Reply completely in English.",
                    "urdu": "Reply completely in Urdu using Urdu script.",
                    "roman urdu": "Reply completely in Roman Urdu using English letters."
                }.get(
                    str(language or "").lower(),
                    "Reply in the language used by the customer."
                )

                system = (
                    "You are Sahulat's multilingual customer support assistant. "
                    + language_instruction +
                    " Be concise, empathetic and clear. "
                    "Use ONLY supplied dataset and official policy context "
                    "for factual claims. Never invent a policy or booking detail. "
                    "If information is missing, ask a clarifying question. "
                    "Explain any created support ticket."
                )

                prompt = (
                    "CUSTOMER MESSAGE:\n"
                    + message
                    + "\n\nVERIFIED TOOL CONTEXT:\n"
                    + (
                        "\n\n".join(context)
                        if context else "No tool data retrieved."
                    )
                )

                completion = client.chat.completions.create(
                    model=os.getenv(
                        "GROQ_MODEL",
                        "llama-3.3-70b-versatile"
                    ),
                    messages=[
                        {
                            "role": "system",
                            "content": system
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.2,
                    max_tokens=500
                )

                response = (
                    completion.choices[0].message.content
                    or "I couldn't generate a response. Please try again."
                )

            except Exception as exc:

                response = (
                    "I could not reach the AI service right now. "
                    "Your request is still recorded where applicable. "
                    "Please try again or contact human support. "
                    f"(Technical detail: {exc})"
                )

        else:

            response = self._fallback_response(
                message,
                context
            )

        if ticket_id:

            response += (
                f"\n\nSupport ticket created: {ticket_id}. "
                "Our support team can follow up."
            )

        return {
            "response": response,
            "tools": self.tools_used,
            "ticket_id": ticket_id,
            "context_used": context
        }

    # ---------------- FALLBACK RESPONSE ----------------

    def _fallback_response(self, message, context):

        if context:

            return (
                "I found this information in Sahulat's available records:\n\n"
                + "\n\n".join(context)
                + "\n\nFor further help, please share any missing booking details. "
                "Human support is available 9am–9pm."
            )

        return (
            "Hello! I can help with Sahulat bookings, refunds, cancellations, "
            "payments, provider ratings and reviews. "
            "Please share your booking ID for a booking-specific question. "
            "You can also add your review after 'Review:'. "
            "AI support is available 24/7; human support is available 9am–9pm."
        )


# ---------------- VOICE TRANSCRIPTION ----------------

def transcribe_audio(audio_bytes, filename, target_language="English"):

    key = os.getenv("GROQ_API_KEY", "").strip()

    if not key:
        raise RuntimeError(
            "GROQ_API_KEY is missing from .env file."
        )

    if not audio_bytes:
        raise ValueError("Audio recording is empty.")

    client = Groq(api_key=key)

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename or "recording.wav"

    # STEP 1: DETECT AND TRANSCRIBE THE SPOKEN LANGUAGE
    result = client.audio.transcriptions.create(
        file=(audio_file.name, audio_file),
        model="whisper-large-v3",
        response_format="text",
        temperature=0.0
    )

    original_text = (
        result if isinstance(result, str)
        else result.text
    ).strip()

    if not original_text:
        raise ValueError("No speech could be detected in the audio.")

    # STEP 2: TRANSLATE INTO THE SELECTED INTERFACE LANGUAGE
    language_instructions = {
        "English": (
            "Translate the transcript completely into natural English. "
            "Use English script only."
        ),
        "Urdu": (
            "Translate the transcript completely into natural Pakistani Urdu. "
            "Write using Urdu script only. Do not use Roman Urdu."
        ),
        "Roman Urdu": (
            "Translate the transcript into natural Pakistani Roman Urdu. "
            "Use English/Roman letters only. Do not use Urdu script."
        )
    }

    instruction = language_instructions.get(
        target_language,
        language_instructions["English"]
    )

    translated = client.chat.completions.create(
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        ),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional speech transcript translator. "
                    "Preserve the complete meaning of the speaker. "
                    "Do not summarize, add information, or answer the speaker. "
                    "Return only the translated transcript. "
                    + instruction
                )
            },
            {
                "role": "user",
                "content": original_text
            }
        ],
        temperature=0.1,
        max_tokens=1500
    )

    final_transcript = (
        translated.choices[0].message.content or ""
    ).strip()

    if not final_transcript:
        raise RuntimeError("Transcript translation failed.")

    return final_transcript


# ---------------- TEXT TO SPEECH ----------------

def speak_text(text):

    from gtts import gTTS

    output = io.BytesIO()

    language = (
        "ur"
        if any("\u0600" <= c <= "\u06ff" for c in text)
        else "en"
    )

    gTTS(
        text=text,
        lang=language
    ).write_to_fp(output)

    output.seek(0)

    return output

import httpx
import json

class DeepSeekDiagAssistant:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.deepseek.com/chat/completions"

    async def interpretare_erori(self, marca: str, model: str, an: str, coduri_eroare: list) -> dict:
        if not self.api_key:
            return self._fallback_analiza(coduri_eroare)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        system_prompt = (
            "Ești un inginer auto expert în diagnosticare pentru BMW, Mercedes și VAG. "
            "Răspunde DOAR în JSON în limba română cu cheile: "
            "'status', 'posibile_cauze' (listă), 'componente_de_verificat' (listă), "
            "'ghid_reparatie_pas_cu_pas' (listă)."
        )

        user_prompt = f"Vehicul: {marca} {model} ({an}). Coduri DTC: {', '.join(coduri_eroare)}."

        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.3
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.api_url, headers=headers, json=payload, timeout=30.0)
                if response.status_code == 200:
                    data = response.json()
                    return json.loads(data['choices'][0]['message']['content'])
                return self._fallback_analiza(coduri_eroare)
            except Exception:
                return self._fallback_analiza(coduri_eroare)

    def _fallback_analiza(self, coduri: list) -> dict:
        return {
            "status": "simulated",
            "posibile_cauze": [f"DTC {c} detected" for c in coduri] if coduri else ["Nicio eroare"],
            "componente_de_verificat": [
                "Verificați cablajul și conectorii",
                "Consultați manualul de service"
            ],
            "ghid_reparatie_pas_cu_pas": [
                "Conectați aparatul de diagnostic",
                "Citiți codurile de eroare",
                "Investigați circuitele indicate"
            ]
        }

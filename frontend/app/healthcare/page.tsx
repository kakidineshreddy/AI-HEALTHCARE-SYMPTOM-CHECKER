"use client";

import { useEffect, useState } from "react";
import { Send, Stethoscope } from "lucide-react";
import { motion } from "framer-motion";
import { apiGet, apiPost } from "@/lib/api";
import { LoadingButton } from "@/components/LoadingButton";
import { SpaceBackground } from "@/components/SpaceBackground";

type Prediction = {
  condition: string;
  confidence: number;
  explanation: string;
  key_symptoms: string[];
  feature_importance: Record<string, number>;
  urgency: string;
};

type PredictResponse = {
  predictions: Prediction[];
  follow_up_questions: string[];
  when_to_see_doctor: string[];
  disclaimer: string;
};

export default function HealthcarePage() {
  const [text, setText] = useState("Fever, cough, sore throat, and fatigue for two days.");
  const [selected, setSelected] = useState<string[]>(["fever", "cough"]);
  const [options, setOptions] = useState<string[]>([]);
  const [result, setResult] = useState<PredictResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    apiGet<{ symptom_options: string[] }>("/api/healthcare/conditions")
      .then((data) => setOptions(data.symptom_options))
      .catch(() => setOptions(["fever", "cough", "fatigue", "headache", "chest pain", "shortness of breath"]));
  }, []);

  async function submit() {
    setLoading(true);
    setError("");
    try {
      const response = await apiPost<PredictResponse, object>("/api/healthcare/predict", {
        symptoms_text: text,
        selected_symptoms: selected
      });
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  }

  function toggle(symptom: string) {
    setSelected((current) => current.includes(symptom) ? current.filter((item) => item !== symptom) : [...current, symptom]);
  }

  return (
    <main className="page">
      <SpaceBackground />
      <div className="content">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 18 }}>
          <div>
            <div className="eyebrow">Responsible AI healthcare</div>
            <h2>AI Healthcare Symptom Checker</h2>
          </div>
          <div className="disclaimer">This is not medical advice. Consult a professional.</div>
        </div>

        <section className="checker-layout">
          <div className="card panel">
            <h3>Symptoms</h3>
            <p>Describe symptoms in your own words and select known symptoms.</p>
            <textarea className="textarea" value={text} onChange={(event) => setText(event.target.value)} />
            <div className="chip-wrap" style={{ marginTop: 14 }}>
              {options.map((symptom) => (
                <button key={symptom} className={`chip ${selected.includes(symptom) ? "active" : ""}`} onClick={() => toggle(symptom)}>
                  {symptom}
                </button>
              ))}
            </div>
            <div style={{ marginTop: 16 }}>
              <LoadingButton loading={loading} className="primary" onClick={submit}>
                <Send size={17} /> Check possibilities
              </LoadingButton>
            </div>
            {error ? <p className="alert">{error}</p> : null}
          </div>

          <div className="card panel chat">
            <div className="message user">{text}</div>
            <div className="message ai">
              <div className="row">
                <Stethoscope size={18} />
                <strong>Possible condition candidates</strong>
              </div>
              <p>This tool suggests possibilities for discussion with a clinician. It does not diagnose.</p>
            </div>

            {result?.predictions.map((prediction, index) => (
              <motion.div
                key={prediction.condition}
                className="card prediction"
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.08 }}
              >
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <h3>{prediction.condition}</h3>
                  <strong>{Math.round(prediction.confidence * 100)}%</strong>
                </div>
                <div className="bar"><span style={{ width: `${prediction.confidence * 100}%` }} /></div>
                <p>{prediction.explanation}</p>
                <small>Key symptoms: {prediction.key_symptoms.join(", ") || "not enough structured symptoms"}</small>
              </motion.div>
            ))}

            {result ? (
              <>
                <div className="message ai">
                  <strong>Follow-up questions</strong>
                  <ul>{result.follow_up_questions.map((question) => <li key={question}>{question}</li>)}</ul>
                </div>
                <div className="message ai">
                  <strong>When to see a doctor</strong>
                  <ul>{result.when_to_see_doctor.map((item) => <li key={item}>{item}</li>)}</ul>
                </div>
              </>
            ) : null}
          </div>
        </section>
      </div>
    </main>
  );
}


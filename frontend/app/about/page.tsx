import { SpaceBackground } from "@/components/SpaceBackground";

export default function AboutPage() {
  return (
    <main className="page">
      <SpaceBackground />
      <section className="content">
        <div className="eyebrow">Architecture and safety</div>
        <h1>About</h1>
        <div className="grid">
          <div className="card project-card">
            <h2>Healthcare safety</h2>
            <p>
              The symptom checker returns multiple possibilities, explains why symptoms matched,
              asks follow-up questions, and repeats that it is not medical advice.
            </p>
          </div>
          <div className="card project-card">
            <h2>Fraud operations</h2>
            <p>
              The fraud dashboard combines supervised risk scoring and anomaly detection with a live WebSocket stream,
              analyst filters, and clear alert states.
            </p>
          </div>
          <div className="card project-card">
            <h2>Deployment</h2>
            <p>
              Frontend targets Vercel, backend targets Render or AWS, and persistence targets Supabase PostgreSQL.
              Docker Compose is included for local service orchestration.
            </p>
          </div>
          <div className="card project-card">
            <h2>ML lifecycle</h2>
            <p>
              Training scripts consume local Kaggle exports and emit joblib artifacts. The API uses deterministic fallbacks
              so demos remain honest before private datasets are downloaded.
            </p>
          </div>
        </div>
      </section>
    </main>
  );
}


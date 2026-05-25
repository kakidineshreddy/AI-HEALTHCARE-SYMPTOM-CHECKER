"use client";

import { useEffect, useMemo, useState } from "react";
import { Activity, Filter, Radar, ShieldAlert } from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { SpaceBackground } from "@/components/SpaceBackground";
import { API_URL, apiGet } from "@/lib/api";

type Tx = {
  transaction_id: string;
  user_id: string;
  region: string;
  amount: number;
  merchant: string;
  risk_score: number;
  is_fraud: boolean;
  created_at: string;
};

type Analytics = {
  total_transactions: number;
  fraud_count: number;
  fraud_rate: number;
  average_risk: number;
  by_region: Record<string, number>;
  risk_trend: { time: string; risk: number; amount: number }[];
};

export default function FraudPage() {
  const [transactions, setTransactions] = useState<Tx[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [region, setRegion] = useState("");
  const [status, setStatus] = useState("Connecting stream");

  useEffect(() => {
    refresh();
    const wsUrl = API_URL.replace("http", "ws") + "/api/fraud/ws";
    const socket = new WebSocket(wsUrl);
    socket.onopen = () => setStatus("Live stream active");
    socket.onmessage = (event) => {
      const payload = JSON.parse(event.data);
      const prediction = payload.prediction;
      const tx = payload.transaction;
      setTransactions((current) => [{
        transaction_id: prediction.transaction_id,
        user_id: tx.user_id,
        region: tx.region,
        amount: tx.amount,
        merchant: tx.merchant,
        risk_score: prediction.risk_score,
        is_fraud: prediction.is_fraud,
        created_at: new Date().toISOString()
      }, ...current].slice(0, 60));
    };
    socket.onerror = () => setStatus("Stream unavailable; showing last fetched records");
    return () => socket.close();
  }, []);

  useEffect(() => {
    const timer = setInterval(refresh, 5000);
    return () => clearInterval(timer);
  }, []);

  async function refresh() {
    const [txData, analyticsData] = await Promise.all([
      apiGet<Tx[]>("/api/fraud/transactions?limit=60").catch(() => []),
      apiGet<Analytics>("/api/fraud/analytics").catch(() => null)
    ]);
    setTransactions((current) => current.length ? current : txData);
    setAnalytics(analyticsData);
  }

  const visibleTransactions = useMemo(
    () => transactions.filter((tx) => !region || tx.region === region),
    [transactions, region]
  );
  const chartData = analytics?.risk_trend.length ? analytics.risk_trend : visibleTransactions.slice(0, 25).reverse().map((tx) => ({
    time: new Date(tx.created_at).toLocaleTimeString(),
    risk: tx.risk_score,
    amount: tx.amount
  }));
  const regions = Array.from(new Set(transactions.map((tx) => tx.region)));

  return (
    <main className="page">
      <SpaceBackground />
      <div className="content">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 18 }}>
          <div>
            <div className="eyebrow">Real-time anomaly detection</div>
            <h2>Fraud Detection Dashboard</h2>
          </div>
          <div className="button"><Radar size={17} /> {status}</div>
        </div>

        <section className="grid">
          <div className="card metric">
            <Activity size={20} />
            <p>Total transactions</p>
            <h2>{analytics?.total_transactions ?? transactions.length}</h2>
          </div>
          <div className="card metric">
            <ShieldAlert size={20} />
            <p>Fraud alerts</p>
            <h2>{analytics?.fraud_count ?? transactions.filter((tx) => tx.is_fraud).length}</h2>
          </div>
          <div className="card metric">
            <p>Fraud rate</p>
            <h2>{Math.round((analytics?.fraud_rate ?? 0) * 100)}%</h2>
          </div>
          <div className="card metric">
            <p>Average risk</p>
            <h2>{Math.round((analytics?.average_risk ?? 0) * 100)}%</h2>
          </div>
        </section>

        <section className="grid section">
          <div className="card chart-panel">
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h3>Risk trend</h3>
              <label className="row">
                <Filter size={16} />
                <select className="select" value={region} onChange={(event) => setRegion(event.target.value)}>
                  <option value="">All regions</option>
                  {regions.map((item) => <option key={item}>{item}</option>)}
                </select>
              </label>
            </div>
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="risk" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="0%" stopColor="#ff4f91" stopOpacity={0.82} />
                    <stop offset="100%" stopColor="#35d9f3" stopOpacity={0.1} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="rgba(255,255,255,0.08)" />
                <XAxis dataKey="time" stroke="#b9c4d6" />
                <YAxis stroke="#b9c4d6" />
                <Tooltip contentStyle={{ background: "#101626", border: "1px solid rgba(255,255,255,0.2)" }} />
                <Area type="monotone" dataKey="risk" stroke="#ff4f91" fill="url(#risk)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <div className="card feed-panel">
            <h3>Live alerts</h3>
            {visibleTransactions.slice(0, 7).map((tx) => (
              <div key={tx.transaction_id} className="prediction">
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <strong>{tx.merchant}</strong>
                  <span className={tx.is_fraud ? "alert" : "safe"}>{Math.round(tx.risk_score * 100)}%</span>
                </div>
                <small>{tx.region} - ${tx.amount.toLocaleString()}</small>
              </div>
            ))}
          </div>
        </section>

        <section className="card panel">
          <h3>Transactions</h3>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>User</th>
                <th>Region</th>
                <th>Merchant</th>
                <th>Amount</th>
                <th>Risk</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {visibleTransactions.slice(0, 18).map((tx) => (
                <tr key={tx.transaction_id}>
                  <td>{tx.transaction_id}</td>
                  <td>{tx.user_id}</td>
                  <td>{tx.region}</td>
                  <td>{tx.merchant}</td>
                  <td>${tx.amount.toLocaleString()}</td>
                  <td>{Math.round(tx.risk_score * 100)}%</td>
                  <td className={tx.is_fraud ? "alert" : "safe"}>{tx.is_fraud ? "Alert" : "Clear"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    </main>
  );
}


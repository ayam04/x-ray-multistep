"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

interface TraceSummary {
    trace_id: string;
    name: string;
    step_count: number;
    created_at: string;
    status: string;
}

export default function Home() {
    const [traces, setTraces] = useState<TraceSummary[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch("/api/traces")
            .then((res) => res.json())
            .then(setTraces)
            .catch(console.error)
            .finally(() => setLoading(false));
    }, []);

    const formatDate = (iso: string) => {
        const date = new Date(iso);
        const now = new Date();
        const diff = now.getTime() - date.getTime();
        const minutes = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);

        if (minutes < 1) return "Just now";
        if (minutes < 60) return `${minutes}m ago`;
        if (hours < 24) return `${hours}h ago`;
        if (days < 7) return `${days}d ago`;
        return date.toLocaleDateString();
    };

    return (
        <div className="container">
            <div className="header">
                <div className="logo">X</div>
                <div>
                    <h1 className="title">X-Ray Dashboard</h1>
                    <p className="subtitle">Debug multi-step algorithmic systems with precision</p>
                </div>
            </div>

            {loading ? (
                <div className="loading">Loading traces</div>
            ) : traces.length === 0 ? (
                <div className="empty-state">
                    <h3>No traces yet</h3>
                    <p>Run the demo pipeline to generate your first trace and see the debugging magic.</p>
                    <code>python demo/competitor_selection.py</code>
                </div>
            ) : (
                <>
                    <div className="stats-row">
                        <div className="stat-card">
                            <div className="stat-value">{traces.length}</div>
                            <div className="stat-label">Total Traces</div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-value">{traces.filter(t => t.status === "completed").length}</div>
                            <div className="stat-label">Completed</div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-value">{traces.reduce((acc, t) => acc + t.step_count, 0)}</div>
                            <div className="stat-label">Total Steps</div>
                        </div>
                    </div>

                    <h3 className="section-title">Recent Traces</h3>
                    <div className="trace-list">
                        {traces.map((trace) => (
                            <Link
                                key={trace.trace_id}
                                href={`/trace?id=${trace.trace_id}`}
                                className="trace-item"
                            >
                                <div className="glass-card">
                                    <div className="card-header">
                                        <span className="card-title">
                                            <span className={`status-dot ${trace.status === "completed" ? "success" : "error"}`}></span>
                                            {trace.name}
                                        </span>
                                        <span className={`badge ${trace.status === "completed" ? "badge-success" : "badge-error"}`}>
                                            {trace.status}
                                        </span>
                                    </div>
                                    <div className="trace-meta">
                                        <span>{trace.trace_id.slice(0, 8)}...</span>
                                        <span>{trace.step_count} steps</span>
                                        <span>{formatDate(trace.created_at)}</span>
                                    </div>
                                </div>
                            </Link>
                        ))}
                    </div>
                </>
            )}
        </div>
    );
}

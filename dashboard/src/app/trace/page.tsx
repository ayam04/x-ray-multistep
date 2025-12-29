"use client";

import { useEffect, useState, Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

interface FilterResult {
    passed: boolean;
    detail: string;
}

interface Evaluation {
    id: string;
    label: string;
    metrics: Record<string, number>;
    filter_results: Record<string, FilterResult>;
    qualified: boolean;
}

interface Step {
    name: string;
    input: Record<string, unknown>;
    output: Record<string, unknown>;
    evaluations: Evaluation[];
    filters_applied: Record<string, unknown>;
    reasoning: string;
    timestamp: string;
    duration_ms: number;
}

interface Trace {
    trace_id: string;
    name: string;
    steps: Step[];
    metadata: Record<string, unknown>;
    created_at: string;
    status: string;
}

function TraceContent() {
    const searchParams = useSearchParams();
    const traceId = searchParams.get("id");
    const [trace, setTrace] = useState<Trace | null>(null);
    const [loading, setLoading] = useState(true);
    const [selectedStep, setSelectedStep] = useState(0);
    const [activeTab, setActiveTab] = useState<"overview" | "evaluations" | "raw">("overview");

    useEffect(() => {
        if (!traceId) return;
        fetch(`/api/traces/${traceId}`)
            .then((res) => res.json())
            .then(setTrace)
            .catch(console.error)
            .finally(() => setLoading(false));
    }, [traceId]);

    if (!traceId) {
        return (
            <div className="container">
                <div className="empty-state">
                    <h3>No trace selected</h3>
                    <p>Select a trace from the dashboard to view its details.</p>
                </div>
            </div>
        );
    }

    if (loading) {
        return <div className="container"><div className="loading">Loading trace</div></div>;
    }

    if (!trace) {
        return (
            <div className="container">
                <div className="empty-state">
                    <h3>Trace not found</h3>
                    <p>The requested trace could not be loaded.</p>
                </div>
            </div>
        );
    }

    const currentStep = trace.steps[selectedStep];
    const passedCount = currentStep?.evaluations.filter((e) => e.qualified).length || 0;
    const failedCount = currentStep?.evaluations.filter((e) => !e.qualified).length || 0;
    const totalDuration = trace.steps.reduce((acc, s) => acc + s.duration_ms, 0);

    return (
        <div className="container">
            <Link href="/" className="back-link">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                    <path d="M10 12L6 8L10 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
                Back to traces
            </Link>

            <div className="header">
                <div className="logo">X</div>
                <div style={{ flex: 1 }}>
                    <h1 className="title">{trace.name}</h1>
                    <p className="subtitle">
                        {trace.trace_id} • {trace.steps.length} steps • {totalDuration.toFixed(0)}ms total
                    </p>
                </div>
                <span className={`badge ${trace.status === "completed" ? "badge-success" : "badge-error"}`}>
                    {trace.status}
                </span>
            </div>

            <div className="main-grid">
                <div className="sidebar">
                    <div className="glass-card">
                        <h3 className="section-title">Pipeline Steps</h3>
                        <div className="step-timeline">
                            {trace.steps.map((step, index) => (
                                <div
                                    key={index}
                                    className={`step-item ${selectedStep === index ? "active" : ""}`}
                                    onClick={() => {
                                        setSelectedStep(index);
                                        setActiveTab("overview");
                                    }}
                                >
                                    <div className="step-number">{index + 1}</div>
                                    <div className="step-content">
                                        <div className="step-name">{formatStepName(step.name)}</div>
                                        <div className="step-meta">
                                            <span>{step.duration_ms.toFixed(1)}ms</span>
                                            {step.evaluations.length > 0 && (
                                                <span>{step.evaluations.length} items</span>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                <div>
                    <div className="glass-card">
                        <div className="card-header">
                            <span className="card-title">{formatStepName(currentStep.name)}</span>
                            {currentStep.evaluations.length > 0 && (
                                <div style={{ display: "flex", gap: 8 }}>
                                    <span className="badge badge-success">{passedCount} passed</span>
                                    <span className="badge badge-error">{failedCount} failed</span>
                                </div>
                            )}
                        </div>

                        {currentStep.reasoning && (
                            <p className="step-reasoning">{currentStep.reasoning}</p>
                        )}

                        <div className="tabs">
                            <button
                                className={`tab ${activeTab === "overview" ? "active" : ""}`}
                                onClick={() => setActiveTab("overview")}
                            >
                                Overview
                            </button>
                            {currentStep.evaluations.length > 0 && (
                                <button
                                    className={`tab ${activeTab === "evaluations" ? "active" : ""}`}
                                    onClick={() => setActiveTab("evaluations")}
                                >
                                    Evaluations
                                </button>
                            )}
                            <button
                                className={`tab ${activeTab === "raw" ? "active" : ""}`}
                                onClick={() => setActiveTab("raw")}
                            >
                                Raw JSON
                            </button>
                        </div>

                        {activeTab === "overview" && (
                            <>
                                <div className="content-section">
                                    <h4 className="section-title">Input</h4>
                                    <div className="json-view">
                                        <pre>{JSON.stringify(currentStep.input, null, 2)}</pre>
                                    </div>
                                </div>

                                {Object.keys(currentStep.filters_applied).length > 0 && (
                                    <div className="content-section">
                                        <h4 className="section-title">Filters Applied</h4>
                                        <div className="json-view">
                                            <pre>{JSON.stringify(currentStep.filters_applied, null, 2)}</pre>
                                        </div>
                                    </div>
                                )}

                                <div className="content-section">
                                    <h4 className="section-title">Output</h4>
                                    <div className="json-view">
                                        <pre>{JSON.stringify(currentStep.output, null, 2)}</pre>
                                    </div>
                                </div>
                            </>
                        )}

                        {activeTab === "evaluations" && (
                            <div className="evaluations-grid">
                                {currentStep.evaluations.map((evaluation, idx) => (
                                    <div
                                        key={evaluation.id}
                                        className={`evaluation-item ${evaluation.qualified ? "" : "failed"}`}
                                        style={{ animationDelay: `${idx * 30}ms` }}
                                    >
                                        <div className="evaluation-header">
                                            <span className="evaluation-label">{evaluation.label}</span>
                                            <span className="evaluation-id">{evaluation.id}</span>
                                        </div>

                                        {Object.keys(evaluation.metrics).length > 0 && (
                                            <div className="metrics-row">
                                                {Object.entries(evaluation.metrics).map(([key, value]) => (
                                                    <span key={key} className="metric-badge">
                                                        {formatFilterName(key)}: {typeof value === "number" ? value.toFixed(2) : value}
                                                    </span>
                                                ))}
                                            </div>
                                        )}

                                        {Object.keys(evaluation.filter_results).length > 0 && (
                                            <div className="filter-results">
                                                {Object.entries(evaluation.filter_results).map(([key, result]) => (
                                                    <div key={key} className="filter-result">
                                                        <span className={`filter-icon ${result.passed ? "pass" : "fail"}`}>
                                                            {result.passed ? "✓" : "✗"}
                                                        </span>
                                                        <span className="filter-name">{formatFilterName(key)}</span>
                                                        <span className={`filter-detail ${result.passed ? "" : "fail"}`}>
                                                            {result.detail}
                                                        </span>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}

                        {activeTab === "raw" && (
                            <div className="json-view" style={{ maxHeight: 600, overflow: "auto" }}>
                                <pre>{JSON.stringify(currentStep, null, 2)}</pre>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default function TracePage() {
    return (
        <Suspense fallback={<div className="container"><div className="loading">Loading</div></div>}>
            <TraceContent />
        </Suspense>
    );
}

function formatStepName(name: string): string {
    return name
        .split("_")
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(" ");
}

function formatFilterName(name: string): string {
    return name
        .split("_")
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(" ");
}

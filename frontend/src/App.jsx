
import { useEffect, useState } from "react";
import {
    getDashboardSummary,
    getModelPerformance,
    getEnginePerformance,
    getConcurrencyPerformance,
    getEngines,
    compareEngines,
    getLatencyPercentiles,
} from "./services/api";

import {
    Activity,
    Cpu,
    Gauge,
    Layers3,
    RefreshCw,
    Zap,
    Server,
    ArrowUpRight,
    Menu,
    AlertCircle,
} from "lucide-react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    BarChart,
    Bar,
    CartesianGrid,
    XAxis,
    YAxis,
    Tooltip,
    Legend,
} from "recharts";


import "./App.css";


function MetricCard({ title, value, subtitle, icon: Icon }) {
    return (
        <div className="metric-card">
            <div className="metric-top">
                <span>{title}</span>
                <Icon size={19} />
            </div>

            <h2>{value ?? "—"}</h2>

            <p>{subtitle}</p>
        </div>
    );
}


function SectionHeader({ title, subtitle }) {
    return (
        <div className="section-header">
            <div>
                <h2>{title}</h2>
                <p>{subtitle}</p>
            </div>
        </div>
    );
}


function App() {
    const [summary, setSummary] = useState(null);
    const [models, setModels] = useState([]);
    const [engines, setEngines] = useState([]);
    const [availableEngines, setAvailableEngines] = useState([]);
    const [concurrency, setConcurrency] = useState([]);
    const [latencyData, setLatencyData] = useState([]);

    const [engineA, setEngineA] = useState("vllm");
    const [engineB, setEngineB] = useState("sglang");
    const [comparison, setComparison] = useState(null);

    const [loading, setLoading] = useState(true);
    const [comparisonLoading, setComparisonLoading] = useState(false);
    const [error, setError] = useState("");

    const latencyChartData = latencyData.map((item) => ({
    name: `${item.model} (${item.engine})`,
    p50: item.avg_p50_latency_ms,
    p90: item.avg_p90_latency_ms,
    p99: item.avg_p99_latency_ms,
    }));

    const fetchDashboard = async () => {
        setLoading(true);
        setError("");

        try {
            const [
                summaryData,
                modelData,
                engineData,
                concurrencyData,
                enginesData,
                percentileData,
            ] = await Promise.all([
                getDashboardSummary(),
                getModelPerformance(),
                getEnginePerformance(),
                getConcurrencyPerformance(),
                getEngines(),
                getLatencyPercentiles()
            ]);

            setSummary(summaryData);
            setModels(modelData.data || []);
            setEngines(engineData.data || []);
            setConcurrency(concurrencyData.data || []);
            setLatencyData(percentileData.data || []);
            const available = enginesData.engines || [];
            setAvailableEngines(available);

            if (available.length > 0) {
                setEngineA(available[0]);
                setEngineB(available[1] || available[0]);
            }

        } catch (err) {
            console.error("Dashboard loading failed:", err);
            setError(
                err.response?.data?.detail ||
                err.message ||
                "Unable to load dashboard data."
            );
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchDashboard();
    }, []);

    const handleCompare = async () => {
        if (!engineA || !engineB || engineA === engineB) {
            setComparison(null);
            return;
        }

        setComparisonLoading(true);

        try {
            const result = await compareEngines(engineA, engineB);
            setComparison(result);
        } catch (err) {
            setComparison({
                error: err.response?.data?.detail ||
                    "Unable to compare engines.",
            });
        } finally {
            setComparisonLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="loading-screen">
                <div className="loading-spinner" />
                <p>Loading inference analytics...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="error-screen">
                <AlertCircle size={32} />
                <h2>Backend connection failed</h2>
                <p>{error}</p>
                <button className="primary-button" onClick={fetchDashboard}>
                    <RefreshCw size={16} /> Retry connection
                </button>
            </div>
        );
    }

    return (
        <div className="dashboard">

            {/* SIDEBAR */}
            <aside className="sidebar">
                <div className="brand">
                    <div className="brand-icon">
                        <Activity size={23} />
                    </div>
                    <div>
                        <h2>Infer<span>Metrics</span></h2>
                        <small>PERFORMANCE ANALYTICS</small>
                    </div>
                </div>

                <div className="nav-label">WORKSPACE</div>

                <nav>
                    <a className="nav-item active" href="#overview">
                        <Gauge size={18} />
                        Overview
                    </a>

                    <a className="nav-item" href="#models">
                        <Layers3 size={18} />
                        Model Analytics
                    </a>

                    <a className="nav-item" href="#engines">
                        <Cpu size={18} />
                        Engine Analytics
                    </a>

                    <a className="nav-item" href="#concurrency">
                        <Activity size={18} />
                        Concurrency
                    </a>
                </nav>

                <div className="sidebar-bottom">
                    <div className="system-status">
                        <span className="status-dot" />
                        API Connected
                    </div>
                    <small>LLM Analytics Platform v1.0</small>
                </div>
            </aside>

            {/* MAIN CONTENT */}
            <main className="main-content">

                <header className="topbar">
                    <div className="mobile-brand">
                        <Menu size={21} />
                        <strong>InferMetrics</strong>
                    </div>

                    <div className="breadcrumb">
                        Workspace <span>/</span> Overview
                    </div>

                    <div className="topbar-right">
                        <span className="live-indicator">
                            <span className="status-dot" />
                            LIVE DATA
                        </span>

                        <button
                            className="icon-button"
                            onClick={fetchDashboard}
                            title="Refresh dashboard"
                        >
                            <RefreshCw size={17} />
                        </button>
                    </div>
                </header>

                <div className="page-content">

                    {/* PAGE TITLE */}
                    <section className="page-heading" id="overview">
                        <div>
                            <div className="eyebrow">
                                INFRASTRUCTURE INTELLIGENCE
                            </div>

                            <h1>Performance Overview</h1>

                            <p>
                                Monitor, analyse and compare LLM inference
                                performance across models and engines.
                            </p>
                        </div>

                        <div className="dataset-badge">
                            <span className="status-dot" />
                            AgentPerfBench
                        </div>
                    </section>

                    {/* KPI CARDS */}
                    <section className="metrics-grid">

                        <MetricCard
                            title="Total Benchmark Runs"
                            value={summary.total_records?.toLocaleString()}
                            subtitle="Processed benchmark records"
                            icon={Activity}
                        />

                        <MetricCard
                            title="AI Models"
                            value={summary.total_models}
                            subtitle="Unique models evaluated"
                            icon={Layers3}
                        />

                        <MetricCard
                            title="Inference Engines"
                            value={summary.total_engines}
                            subtitle="Available engine platforms"
                            icon={Cpu}
                        />

                        <MetricCard
                            title="Hardware Configurations"
                            value={summary.total_hardware_configs}
                            subtitle="Unique hardware setups"
                            icon={Server}
                        />

                    </section>

                    {/* MODEL AND ENGINE CHARTS */}
                    <section className="charts-grid">

                        <div className="panel" id="models">
                            <SectionHeader
                                title="Model Latency"
                                subtitle="Average end-to-end latency by model"
                            />

                            <div className="chart-container">
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart
                                        data={models}
                                        layout="vertical"
                                        margin={{
                                            left: 15,
                                            right: 20,
                                            top: 10,
                                            bottom: 10
                                        }}
                                    >
                                        <CartesianGrid
                                            stroke="#202020"
                                            horizontal={false}
                                        />

                                        <XAxis
                                            type="number"
                                            stroke="#777"
                                            tick={{ fontSize: 11 }}
                                        />

                                        <YAxis
                                            type="category"
                                            dataKey="model"
                                            width={110}
                                            stroke="#999"
                                            tick={{ fontSize: 10 }}
                                        />

                                        <Tooltip
                                            contentStyle={{
                                                background: "#111",
                                                border: "1px solid #333",
                                                borderRadius: "8px",
                                                color: "#fff"
                                            }}
                                        />

                                        <Bar
                                            dataKey="avg_latency_ms"
                                            fill="#04B84C"
                                            radius={[0, 5, 5, 0]}
                                        />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                        <div className="panel" id="engines">
                            <SectionHeader
                                title="Engine Throughput"
                                subtitle="Average requests processed per second"
                            />

                            <div className="chart-container">
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={engines}>
                                        <CartesianGrid
                                            stroke="#202020"
                                            vertical={false}
                                        />

                                        <XAxis
                                            dataKey="engine"
                                            stroke="#888"
                                            tick={{ fontSize: 12 }}
                                        />

                                        <YAxis
                                            stroke="#888"
                                            tick={{ fontSize: 11 }}
                                        />

                                        <Tooltip
                                            contentStyle={{
                                                background: "#111",
                                                border: "1px solid #333",
                                                borderRadius: "8px",
                                                color: "#fff"
                                            }}
                                        />

                                        <Bar
                                            dataKey="avg_throughput"
                                            fill="#04B84C"
                                            radius={[5, 5, 0, 0]}
                                        />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                    </section>

                    {/* CONCURRENCY CHART */}
                    <section className="panel concurrency-panel" id="concurrency">
                        <SectionHeader
                            title="Concurrency vs Latency"
                            subtitle="How request concurrency affects average end-to-end latency"
                        />

                        <div className="chart-container large-chart">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart
                                    data={concurrency}
                                    margin={{
                                        top: 15,
                                        right: 25,
                                        left: 5,
                                        bottom: 5
                                    }}
                                >
                                    <CartesianGrid
                                        stroke="#202020"
                                        strokeDasharray="3 3"
                                    />

                                    <XAxis
                                        dataKey="concurrency"
                                        stroke="#888"
                                        tick={{ fontSize: 12 }}
                                        label={{
                                            value: "Concurrency",
                                            position: "insideBottom",
                                            offset: -2,
                                            fill: "#888"
                                        }}
                                    />

                                    <YAxis
                                        stroke="#888"
                                        tick={{ fontSize: 12 }}
                                    />

                                    <Tooltip
                                        contentStyle={{
                                            background: "#111",
                                            border: "1px solid #333",
                                            borderRadius: "8px",
                                            color: "#fff"
                                        }}
                                    />

                                    <Line
                                        type="monotone"
                                        dataKey="avg_latency_ms"
                                        stroke="#04B84C"
                                        strokeWidth={3}
                                        dot={{
                                            fill: "#04B84C",
                                            r: 4
                                        }}
                                        activeDot={{ r: 6 }}
                                    />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </section>

                    {/* ENGINE COMPARISON */}
                    <section className="panel comparison-panel">
                        <SectionHeader
                            title="Engine Comparison"
                            subtitle="Compare inference engines under matched benchmark conditions"
                        />

                        <div className="comparison-controls">

                            <div className="select-group">
                                <label>ENGINE A</label>

                                <select
                                    value={engineA}
                                    onChange={(e) => {
                                        setEngineA(e.target.value);
                                        setComparison(null);
                                    }}
                                >
                                    {availableEngines.map((engine) => (
                                      <option key={engine} value={engine}>
                                        {engine}
                                      </option>
                                    ))}
                                </select>
                            </div>

                            <div className="vs-label">VS</div>

                            <div className="select-group">
                                <label>ENGINE B</label>

                                <select
                                    value={engineB}
                                    onChange={(e) => {
                                        setEngineB(e.target.value);
                                        setComparison(null);
                                    }}
                                >
                                    {availableEngines.map((engine) => (
                                      <option key={engine} value={engine}>
                                        {engine}
                                      </option>
                                    ))}
                                </select>
                            </div>

                            <button
                                className="primary-button"
                                onClick={handleCompare}
                                disabled={
                                    comparisonLoading ||
                                    engineA === engineB
                                }
                            >
                                <Zap size={16} />
                                {comparisonLoading
                                    ? "Comparing..."
                                    : "Compare engines"}
                            </button>

                        </div>

                        {comparison && (
                            <div className="comparison-result">

                                {comparison.error ? (
                                    <p className="error-text">
                                        {comparison.error}
                                    </p>
                                ) : (
                                    <>
                                        <div className="comparison-count">
                                            <span className="status-dot" />
                                            {comparison.matched_configurations}
                                            {" "}matched configurations
                                        </div>

                                        {comparison.matched_configurations === 0 ? (
                                            <p>
                                                No matching benchmark
                                                configurations found.
                                            </p>
                                        ) : (
                                            <div className="comparison-table-wrap">
                                                <table>
                                                    <thead>
                                                        <tr>
                                                            <th>Model</th>
                                                            <th>Hardware</th>
                                                            <th>Concurrency</th>
                                                            <th>Latency A</th>
                                                            <th>Latency B</th>
                                                            <th>Latency Difference</th>
                                                        </tr>
                                                    </thead>

                                                    <tbody>
                                                        {comparison.comparisons
                                                            .slice(0, 10)
                                                            .map((row, index) => (
                                                                <tr key={index}>
                                                                    <td>{row.model}</td>
                                                                    <td>{row.hardware}</td>
                                                                    <td>{row.concurrency}</td>
                                                                    <td>
                                                                        {row[`mean_e2el_ms_${engineA}`]} ms
                                                                    </td>
                                                                    <td>
                                                                        {row[`mean_e2el_ms_${engineB}`]} ms
                                                                    </td>
                                                                    <td className={
                                                                        row.latency_difference_ms < 0
                                                                            ? "positive-text"
                                                                            : row.latency_difference_ms > 0
                                                                                ? "negative-text"
                                                                                : ""
                                                                    }>
                                                                        {row.latency_difference_ms} ms
                                                                    </td>
                                                                </tr>
                                                            ))}
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}
                                    </>
                                )}
                            </div>
                        )}

                    </section>

                    {/* MODEL PERFORMANCE TABLE */}
                    <section className="panel table-panel">
                        <SectionHeader
                            title="Model Performance Details"
                            subtitle="Aggregated benchmark performance across models"
                        />

                        <div className="table-wrap">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Model</th>
                                        <th>Total Runs</th>
                                        <th>Avg Latency</th>
                                        <th>Avg TTFT</th>
                                        <th>Avg TPOT</th>
                                        <th>Avg Throughput</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {models.map((model) => (
                                        <tr key={model.model}>
                                            <td className="model-name">
                                                {model.model}
                                            </td>
                                            <td>{model.total_runs}</td>
                                            <td>{model.avg_latency_ms} ms</td>
                                            <td>{model.avg_ttft_ms} ms</td>
                                            <td>{model.avg_tpot_ms} ms</td>
                                            <td>
                                                {model.avg_throughput}
                                                <ArrowUpRight
                                                    size={13}
                                                    className="inline-icon"
                                                />
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </section>



                    {/* LATENCY PERCENTILE ANALYSIS */}
                    <section className="panel" id="latency-percentiles">
                        <SectionHeader
                            title="Latency Percentile Analysis"
                            subtitle="Average run-level p50, p90 and p99 latency by model and engine"
                        />

                        {latencyChartData.length > 0 ? (
                            <div className="chart-container percentile-chart">
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart
                                        data={latencyChartData}
                                        margin={{
                                            top: 15,
                                            right: 20,
                                            left: 5,
                                            bottom: 75,
                                        }}
                                    >
                                        <CartesianGrid
                                            stroke="#202020"
                                            strokeDasharray="3 3"
                                            vertical={false}
                                        />
                                        <XAxis
                                            dataKey="name"
                                            stroke="#888"
                                            angle={-35}
                                            textAnchor="end"
                                            interval={0}
                                            height={85}
                                            tick={{ fontSize: 10 }}
                                        />
                                        <YAxis
                                            stroke="#888"
                                            tick={{ fontSize: 11 }}
                                            label={{
                                                value: "Latency (ms)",
                                                angle: -90,
                                                position: "insideLeft",
                                                fill: "#888",
                                            }}
                                        />
                                        <Tooltip
                                            contentStyle={{
                                                background: "#111",
                                                border: "1px solid #333",
                                                borderRadius: "8px",
                                                color: "#fff",
                                            }}
                                            formatter={(value, name) => [
                                                `${Number(value).toFixed(2)} ms`,
                                                name,
                                            ]}
                                        />
                                        <Legend />
                                        <Bar
                                            dataKey="p50"
                                            name="P50"
                                            fill="#04B84C"
                                            radius={[3, 3, 0, 0]}
                                        />
                                        <Bar
                                            dataKey="p90"
                                            name="P90"
                                            fill="#6BCB8B"
                                            radius={[3, 3, 0, 0]}
                                        />
                                        <Bar
                                            dataKey="p99"
                                            name="P99"
                                            fill="#A8A8A8"
                                            radius={[3, 3, 0, 0]}
                                        />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>
                        ) : (
                            <p className="error-text">
                                No latency percentile data available.
                            </p>
                        )}
                    </section>


                    <footer className="footer">
                        <span>InferMetrics © 2026</span>
                        <span>Powered by AgentPerfBench & FastAPI</span>
                    </footer>

                </div>
            </main>
        </div>
    );
}

export default App;

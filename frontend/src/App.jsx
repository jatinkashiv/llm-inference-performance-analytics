
import { useEffect, useState } from "react";

import {
    getDashboardSummary,
    getModels,
    getEngines
} from "./services/api";

function App() {
    const [summary, setSummary] = useState(null);
    const [models, setModels] = useState([]);
    const [engines, setEngines] = useState([]);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        const fetchDashboardData = async () => {
            try {
                const [summaryData, modelData, engineData] =
                    await Promise.all([
                        getDashboardSummary(),
                        getModels(),
                        getEngines()
                    ]);

                setSummary(summaryData);
                setModels(modelData.models);
                setEngines(engineData.engines);

            } catch (err) {
                console.error("API connection error:", err);

                setError(
                    err.response?.data?.detail ||
                    "Unable to connect to FastAPI backend."
                );

            } finally {
                setLoading(false);
            }
        };

        fetchDashboardData();
    }, []);

    if (loading) {
        return <h2>Connecting to backend...</h2>;
    }

    if (error) {
        return <h2>Backend Error: {error}</h2>;
    }

    return (
        <div style={{ padding: "30px", fontFamily: "Arial" }}>
            <h1>LLM Inference Performance Analytics</h1>

            <h2>Backend Connection Successful!</h2>

            <h3>Dataset Summary</h3>

            <p>Total Records: {summary.total_records}</p>
            <p>Total Models: {summary.total_models}</p>
            <p>Total Engines: {summary.total_engines}</p>
            <p>Total Hardware Configurations: {summary.total_hardware_configs}</p>

            <h3>Available Models</h3>

            <ul>
                {models.map((model) => (
                    <li key={model}>{model}</li>
                ))}
            </ul>

            <h3>Available Engines</h3>

            <ul>
                {engines.map((engine) => (
                    <li key={engine}>{engine}</li>
                ))}
            </ul>
        </div>
    );
}

export default App;

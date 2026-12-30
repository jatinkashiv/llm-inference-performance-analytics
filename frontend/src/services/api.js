
import axios from "axios";

const api = axios.create({
    baseURL: "http://127.0.0.1:8000",
    timeout: 15000,
});

export const getDashboardSummary = async () =>
    (await api.get("/performance/summary")).data;

export const getModels = async () =>
    (await api.get("/models")).data;

export const getEngines = async () =>
    (await api.get("/engines")).data;

export const getModelPerformance = async () =>
    (await api.get("/performance/models")).data;

export const getEnginePerformance = async () =>
    (await api.get("/performance/engines")).data;

export const getConcurrencyPerformance = async () =>
    (await api.get("/performance/concurrency")).data;

export const compareEngines = async (engineA, engineB) =>
    (await api.get("/performance/compare-engines", {
        params: {
            engine_a: engineA,
            engine_b: engineB,
        },
    })).data;

export const getLatencyPercentiles = async () =>
    (await api.get("/performance/latency-percentiles")).data;

export default api;

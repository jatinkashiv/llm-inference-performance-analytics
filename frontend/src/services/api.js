
import axios from "axios";

const api = axios.create({
    baseURL: "http://127.0.0.1:8000",
    headers: {
        "Content-Type": "application/json"
    },
    timeout: 10000
});

export const getDashboardSummary = async () => {
    const response = await api.get("/performance/summary");
    return response.data;
};

export const getModels = async () => {
    const response = await api.get("/models");
    return response.data;
};

export const getEngines = async () => {
    const response = await api.get("/engines");
    return response.data;
};

export const getEnginePerformance = async () => {
    const response = await api.get("/performance/engines");
    return response.data;
};

export const getModelPerformance = async () => {
    const response = await api.get("/performance/models");
    return response.data;
};

export default api;

import axios from 'axios'

const apiBaseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const client = axios.create({
    baseURL: `${apiBaseURL}/api`,
    headers: {
        'Content-Type': 'application/json'
    }
})

export const createRepo = async (url) => {
    const res = await client.post('/repos/', {
        url
    })
    return res.data;
}

export const getRepo = async (id) => {
    const res = await client.get(`/repos/${id}/`);
    return res.data;
}

export const listRepos = async () => {
    const res = await client.get('/repos/list/')
    return res.data;
}

export const search = async (query, repositoryId, limit = 10) => {
    const res = await client.post('/search/', {
        query, repository_id: repositoryId, limit
    })
    return res.data;
}

export const explain = async (question, repositoryId) => {
    const res = await client.post('/explain/', {
        question, repository_id: repositoryId
    })
    return res.data;
}

export const getSymbol = async (name, repositoryId) => {
    const res = await client.get(`/symbols/${name}/`, {
        params: { repository_id: repositoryId }
    })
    return res.data
}

export const listChunks = async (repositoryId) => {
    const res = client.get('/chunks/', { params: { repository_id: repositoryId } })
    return res.data;
}

export const listChatSessions = async (repositoryId) => {
    const res = await client.get('/chat-sessions/', { params: { repository_id: repositoryId } })
    return res.data;
}

export const getChunk = async (chunkId) => {
    const res = await client.get(`/chunks/${chunkId}/`)
    return res.data;
}

export default client;
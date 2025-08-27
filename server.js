/*
================================================================================
|                                                                              |
|   File: server.js (Bus Announcer Version)                                    |
|   Description: This server is configured for the bus announcement system.    |
|                                                                              |
================================================================================
*/

const express = require('express');
const cors = require('cors');
const path = require('path');
const { generateAnnouncement, getApp_Data } = require('./generate.js');

const app = express();
const port = 5003; // Using a new port to avoid conflicts

// --- Middleware ---
app.use(cors()); 
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// --- API Routes ---
app.get('/', (req, res) => {
    res.send('Bus Announcement Backend is running!');
});

// A new endpoint to provide the lists for the frontend dropdowns
app.get('/api/data', (req, res) => {
    const data = getApp_Data();
    res.json(data);
});

app.post('/api/generate', generateAnnouncement);

// --- Start the Server ---
app.listen(port, () => {
    console.log(`Server is listening on http://localhost:${port}`);
});

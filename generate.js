/*
================================================================================
|                                                                              |
|   File: generate.js (Bus FFmpeg Version)                                     |
|   Description: This version uses FFmpeg to merge audio files for the bus     |
|                announcement system based on the provided logic.              |
|                                                                              |
================================================================================
*/
const { exec } = require('child_process');
const fs = require('fs');
const path = require('path');

// --- Data for Dropdowns ---
const destinations = [
    "tenali", "nara_koduru", "vadlamudi", "guntur", "vijayawada",
    "mangalagiri", "duggirala", "ponnuru", "alapadu", "moparru",
    "pyaparru", "yelavarru", "cherukupalli", "amartaluru", "modukuru",
    "chinaparimi", "repalle", "bhattiprolu", "mulpuru"
];

const busTypes = [
    "Express", "Deluxe", "Super Luxury", "Palle Velugu"
];

// Function to send initial data to the frontend
const getApp_Data = () => {
    return { destinations, busTypes };
};

// --- Main Announcement Generation Function ---
const generateAnnouncement = async (req, res) => {
    const { bus_number, start, end, via_routes, platform_number, bus_type } = req.body;

    if (!start || !end || !platform_number || !bus_type) {
        return res.status(400).json({ error: "Missing required fields" });
    }

    // --- Build the list of audio file names ---
    const audioFileNames = [];
    
    // Telugu Announcement
    audioFileNames.push("dayachesi.mp3");

    // Bus Number (handle alphanumeric characters)
    if (bus_number) {
        // A simple regex to split letters and numbers
        const parts = bus_number.match(/[a-zA-Z]+|[0-9]+/g) || [];
        parts.forEach(part => {
            if (isNaN(part)) { // It's a string like 'AP'
                audioFileNames.push(`${part.toLowerCase()}_tel.mp3`);
            } else { // It's a number string
                part.split('').forEach(digit => audioFileNames.push(`${digit}_tel.mp3`));
            }
        });
    }

    // Route
    audioFileNames.push(`${start}.mp3`, "nundi.mp3");

    // Via Routes
    if (via_routes && via_routes.length > 0) {
        via_routes.forEach(route => audioFileNames.push(`${route}.mp3`));
    }
     audioFileNames.push(`meeduga.mp3`); 

    audioFileNames.push(`${end}.mp3`, "vellavalsina.mp3");

    // Bus Type
    audioFileNames.push(`${bus_type}.mp3`,"service.mp3");
    audioFileNames.push(`${platform_number}_tel.mp3`); 

    audioFileNames.push("bayalu.mp3");

    // Platform Number
   // Assuming a file like "platform_5.mp3"
   

    // --- Use FFmpeg to merge the audio files ---
    const audioFilesDir = path.join(__dirname, 'audio_files');
    const outputDir = path.join(__dirname, 'public', 'announcements');
    if (!fs.existsSync(outputDir)) {
        fs.mkdirSync(outputDir, { recursive: true });
    }

    const outputFileName = `APSRTC_${bus_number || 'ANNC'}_${Date.now()}.mp3`;
    const outputFilePath = path.join(outputDir, outputFileName);
    const listFileName = `audio_list_${Date.now()}.txt`;
    const listFilePath = path.join(__dirname, listFileName);
    
    const audioFilePaths = audioFileNames.map(file => path.join(audioFilesDir, file));
    const validFiles = audioFilePaths.filter(file => fs.existsSync(file));
    
    if (validFiles.length !== audioFilePaths.length) {
        const missingFiles = audioFilePaths.filter(file => !fs.existsSync(file));
        console.warn("Warning: The following audio files are missing:", missingFiles);
    }
    
    const fileContent = validFiles.map(file => `file '${file.replace(/\\/g, '/')}'`).join('\n');
    fs.writeFileSync(listFilePath, fileContent);

    const command = `ffmpeg -y -f concat -safe 0 -i "${listFilePath}" -c copy "${outputFilePath}"`;

    exec(command, (error, stdout, stderr) => {
        fs.unlinkSync(listFilePath);

        if (error) {
            console.error(`FFmpeg Error: ${stderr}`);
            return res.status(500).json({ error: 'Failed to generate announcement audio.' });
        }
        
        res.json({
            audioUrl: `/announcements/${outputFileName}`
        });
    });
};

module.exports = { generateAnnouncement, getApp_Data };

import gradio as gr
import os
import subprocess

# List of available destinations for dropdowns
destinations = [
    "tenali", "nara_koduru", "vadlamudi", "guntur", "vijayawada",
    "mangalagiri", "duggirala", "ponnuru", "alapadu", "moparru",
    "pyaparru", "yelavarru", "cherukupalli", "amartaluru", "modukuru",
    "chinaparimi", "repalle", "bhattiprolu", "mulpuru"
]

# List of available bus types for the dropdown
bus_types = [
    "Express",
    "Deluxe",
    "Super Luxury",
    "Palle Velugu"
]

def merge_with_ffmpeg(audios, output_file):
    """
    Merges multiple audio files into one using FFmpeg.
    Checks for the existence of audio files before merging.
    """
    valid_files = []
    missing_files = []

    # Check which audio files exist and which are missing
    for au in audios:
        # Simple check to ensure the audio file name is valid
        if au and os.path.exists(au):
            valid_files.append(au)
        else:
            missing_files.append(au)

    if missing_files:
        print(f"⚠ Warning: Missing audio files: {', '.join(filter(None, missing_files))}")

    if not valid_files:
        print("❌ Error: No valid audio files found to merge.")
        # Return an error message or a silent audio file path
        return "Error: No valid audio files found."

    # Create a temporary file list for FFmpeg
    list_file = "audio_list.txt"
    with open(list_file, "w", encoding='utf-8') as f:
        for au in valid_files:
            f.write(f"file '{au}'\n")

    # FFmpeg command to concatenate audio files
    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_file]

    try:
        # Execute the FFmpeg command
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ FFmpeg Error: {e.stderr}")
        os.remove(list_file)
        return f"Error during audio merge: {e.stderr}"
    except Exception as e:
        print(f"❌ Unexpected Error: {str(e)}")
        os.remove(list_file)
        return f"An unexpected error occurred: {str(e)}"

    # Clean up the temporary file
    os.remove(list_file)
    return output_file

def generate_announcement(bus_number, start, end, via_routes, platform_number, bus_type):
    """
    Generates the complete bus announcement audio based on the new logic.
    """
    # --- 1. Define Audio Files based on new logic ---
    audios = []

    # --- Telugu Announcement ---
    audios.append("dayachesi.mp3") # "Attention please"

    # Announce Bus Number (digit by digit)
    if bus_number:
        for digit in list(bus_number):
            audios.append(f"{digit}_tel.mp3")

    # Announce Route
    audios.append(f"{start}.mp3")
    audios.append("nundi.mp3") # "from"

    # Announce Via Stations if any are selected
    if via_routes:
        for route in via_routes:
            audios.append(f"{route}.mp3")

    audios.append(f"{end}.mp3")
    audios.append("vellavalsina.mp3") # "bound for"

    # Announce Bus Type (using the selected bus_type)
    if bus_type:
        audios.append(f"{bus_type}.mp3")

    audios.append("bayalu.mp3") # "is ready to depart"

    # Announce Platform Number
    if platform_number:
        audios.append(f"{platform_number}.mp3") # "platform number"
        for digit in list(platform_number):
            audios.append(f"{digit}_tel.mp3")
        audios.append("nundi.mp3") # "from"

    # --- 2. Generate Final Audio File ---
    announcement_file = f"APSRTC_{bus_number or 'ANNC'}.mp3"
    final_audio_path = merge_with_ffmpeg(audios, announcement_file)

    # --- 3. Return Details for UI Update ---
    # Format via_routes list into a readable string
    via_display = ", ".join(via_routes) if via_routes else "None"

    return bus_number, start, end, via_display, bus_type, platform_number, final_audio_path


# --- Gradio Interface ---
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("## 🚌 APSRTC Bus Announcement System")

    with gr.Row():
        # Column for core details
        with gr.Column(scale=2):
            bus_number_input = gr.Textbox(label="Bus Number", placeholder="e.g., AP26Z1234")
            platform_number_input = gr.Textbox(label="Platform Number", placeholder="e.g., 5")
            bus_type_dropdown = gr.Dropdown(label="Bus Type", choices=bus_types, value="Palle Velugu")

        # Column for route details
        with gr.Column(scale=3):
            start_dropdown = gr.Dropdown(label="Start Destination", choices=destinations, value="tenali", filterable=True)
            end_dropdown = gr.Dropdown(label="End Destination", choices=destinations, value="guntur", filterable=True)

    # Full-width component for 'via' routes, now a searchable multi-select dropdown
    via_dropdown = gr.Dropdown(label="Via Routes", choices=destinations, multiselect=True, filterable=True)

    # Generate button
    generate_button = gr.Button("Generate Announcement", variant="primary")

    gr.Markdown("---")
    gr.Markdown("### Announcement Details & Audio")

    # Section to display the generated announcement details
    with gr.Row():
        with gr.Column():
            bus_no_display = gr.Markdown("**Bus Number:**")
            start_display = gr.Markdown("**From:**")
            end_display = gr.Markdown("**To:**")
        with gr.Column():
            via_display_output = gr.Markdown("**Via:**")
            bus_type_display = gr.Markdown("**Bus Type:**")
            platform_display = gr.Markdown("**Platform No:**")

    # Audio output
    output_audio = gr.Audio(label="Generated Announcement", type="filepath")

    def update_ui(bus_number, start, end, via_routes, platform_number, bus_type):
        """
        Wrapper function to call the announcement generator and update all UI outputs.
        """
        b_num, s, e, v, b_type, p_num, audio_path = generate_announcement(
            bus_number, start, end, via_routes, platform_number, bus_type
        )

        # Return formatted strings and the audio path to update the Gradio components
        return (
            f"**Bus Number:** {b_num}",
            f"**From:** {s}",
            f"**To:** {e}",
            f"**Via:** {v}",
            f"**Bus Type:** {b_type}",
            f"**Platform No:** {p_num}",
            audio_path
        )

    # Connect the button to the update function
    generate_button.click(
        fn=update_ui,
        inputs=[
            bus_number_input,
            start_dropdown,
            end_dropdown,
            via_dropdown, # Changed from CheckboxGroup to Dropdown
            platform_number_input,
            bus_type_dropdown
        ],
        outputs=[
            bus_no_display,
            start_display,
            end_display,
            via_display_output,
            bus_type_display,
            platform_display,
            output_audio
        ]
    )

# Launch the app
if __name__ == "__main__":
    demo.launch(share=True)

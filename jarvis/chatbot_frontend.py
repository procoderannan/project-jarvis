import customtkinter as ctk
import threading
import random
import time
import chatbot_backend as cb

ctk.set_appearance_mode("Dark")

class JarvisChatbotGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("A.I.R.I.S. - Jarvis Terminal")
        self.geometry("1180x680")  
        
        # UI States
        self.sidebar_hidden = False
        self.current_font_size = 14
        self.current_theme_mode = "Jarvis"
        self.is_speaking = False  
        
        self.latency_history = [220, 280, 310, 240, 410, 380, 320, 290, 350, 420] 
        self.current_latency = 342 
        
        # Grid Layout Setup
        self.grid_columnconfigure(0, weight=1 if not self.sidebar_hidden else 0)
        self.grid_columnconfigure(1, weight=4)
        self.grid_columnconfigure(2, weight=1)  
        self.grid_rowconfigure(0, weight=1)

        self.apply_theme_colors()

        # ==========================================
        # 📂 LEFT SIDEBAR (COLUMN 0) - DYNAMIC RECENT LOGS
        # ==========================================
        self.sidebar_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=self.sidebar_bg)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(1, weight=1)

        self.sidebar_header_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.sidebar_header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        
        self.recents_label = ctk.CTkLabel(
            self.sidebar_header_frame, text="SYSTEM LOGS", 
            font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=13, weight="bold"),
            text_color=self.accent_color
        )
        self.recents_label.pack(side="left")

        self.settings_btn = ctk.CTkButton(
            self.sidebar_header_frame, text="⚙️", width=30, height=30,
            fg_color="transparent", hover_color=self.btn_hover_color,
            text_color=self.accent_color, font=ctk.CTkFont(size=16),
            command=self.open_settings_window
        )
        self.settings_btn.pack(side="right")

        # Interactive Chat History Container
        self.history_scroll = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        self.history_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.clear_btn = ctk.CTkButton(
            self.sidebar_frame, text="Clear System Logs", 
            fg_color="#ef4444" if self.current_theme_mode == "Normal" else "#7f1d1d",
            hover_color="#b91c1c", text_color="white", command=self.clear_chat_display
        )
        self.clear_btn.grid(row=2, column=0, padx=15, pady=15, sticky="ew")

        # ==========================================
        # 💬 CENTER MAIN CHAT WINDOW (COLUMN 1)
        # ==========================================
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=self.main_bg)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=2, pady=0)
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=45)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        
        self.toggle_sidebar_btn = ctk.CTkButton(
            self.header_frame, text="☰ Menu", width=60, 
            fg_color=self.btn_bg, hover_color=self.btn_hover_color, text_color=self.text_color,
            command=self.toggle_sidebar
        )
        self.toggle_sidebar_btn.pack(side="left")

        self.title_label = ctk.CTkLabel(
            self.header_frame, text="⚡ J.A.R.V.I.S. INTERACTION TERMINAL", 
            font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=15, weight="bold"),
            text_color=self.accent_color
        )
        self.title_label.pack(side="left", padx=15)

        self.chat_display = ctk.CTkTextbox(
            self.main_frame, font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=self.current_font_size),
            fg_color=self.chat_box_bg, text_color=self.text_color, border_width=1, border_color=self.accent_color if self.current_theme_mode == "Jarvis" else "transparent"
        )
        self.chat_display.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.chat_display.configure(state="disabled")

        self.input_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.input_frame.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.entry_field = ctk.CTkEntry(
            self.input_frame, placeholder_text="Input query console sequence...", 
            font=ctk.CTkFont(size=14), fg_color=self.chat_box_bg, text_color=self.text_color,
            border_color=self.accent_color if self.current_theme_mode == "Jarvis" else "gray"
        )
        self.entry_field.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.entry_field.bind("<Return>", lambda event: self.send_text_message())

        self.send_button = ctk.CTkButton(
            self.input_frame, text="EXECUTE", width=90, 
            fg_color=self.accent_color, text_color="#000000" if self.current_theme_mode == "Jarvis" else "white",
            hover_color=self.btn_hover_color, font=ctk.CTkFont(weight="bold"), command=self.send_text_message
        )
        self.send_button.grid(row=0, column=1, padx=2)

        self.mic_button = ctk.CTkButton(
            self.input_frame, text="🎙️ AUDIO", width=70, 
            fg_color="#10b981" if self.current_theme_mode == "Normal" else "#064e3b",
            hover_color="#059669", text_color="white", command=self.start_voice_thread
        )
        self.mic_button.grid(row=0, column=2, padx=2)

        # ==========================================
        # 📊 RIGHT TELEMETRY PANEL (COLUMN 2)
        # ==========================================
        self.right_panel = ctk.CTkFrame(self, corner_radius=0, fg_color=self.sidebar_bg)
        self.right_panel.grid(row=0, column=2, sticky="nsew")
        self.right_panel.grid_rowconfigure(1, weight=1) 
        self.right_panel.grid_rowconfigure(3, weight=0) 

        self.telemetry_label = ctk.CTkLabel(
            self.right_panel, text="📊 CORE TELEMETRY", 
            font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=13, weight="bold"),
            text_color=self.accent_color
        )
        self.telemetry_label.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.matrix_box = ctk.CTkTextbox(
            self.right_panel, font=ctk.CTkFont(family="Courier", size=11),
            fg_color=self.chat_box_bg, text_color=self.accent_color, border_width=1, border_color=self.btn_bg
        )
        self.matrix_box.grid(row=1, column=0, padx=15, pady=5, sticky="nsew")
        
        self.wave_label = ctk.CTkLabel(
            self.right_panel, text="🔊 VOICE EQ  |  📉 API LATENCY MATRIX", 
            font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=11, weight="bold"),
            text_color=self.accent_color
        )
        self.wave_label.grid(row=2, column=0, padx=15, pady=(15, 2), sticky="w")

        self.deck_container = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.deck_container.grid(row=3, column=0, padx=15, pady=(0, 20), sticky="ew")
        self.deck_container.grid_columnconfigure(0, weight=1) 
        self.deck_container.grid_columnconfigure(1, weight=1) 

        self.visualizer_canvas = ctk.CTkCanvas(
            self.deck_container, height=110, width=110, bg=self.chat_box_bg, 
            highlightbackground=self.accent_color if self.current_theme_mode == "Jarvis" else self.btn_bg, highlightthickness=1
        )
        self.visualizer_canvas.grid(row=0, column=0, padx=(0, 5), sticky="nsew")

        self.graph_canvas = ctk.CTkCanvas(
            self.deck_container, height=110, width=110, bg=self.chat_box_bg,
            highlightbackground=self.accent_color if self.current_theme_mode == "Jarvis" else self.btn_bg, highlightthickness=1
        )
        self.graph_canvas.grid(row=0, column=1, padx=(5, 0), sticky="nsew")

        # Initial loop drivers
        self.update_matrix_telemetry()
        self.animate_audio_visualizer()
        self.draw_latency_graph()
        
        # Load the sidebar lists via background async threading to prevent frame-lag on initialization
        threading.Thread(target=self.load_sidebar_history, daemon=True).start()

        self.display_message("SYSTEM", "Jarvis online. 3-Zone historical framework synchronized.")

    # ==========================================
    # 🗂️ ASYNC SIDEBAR POPULATION ENGINE
    # ==========================================
    def load_sidebar_history(self):
        """Fetches historical strings and asks Gemini for summaries to draw UI button targets."""
        # Clean any old placeholder layouts
        for child in self.history_scroll.winfo_children():
            child.destroy()
            
        sessions = cb.parse_past_sessions()
        
        # Active session item static indicator block pinned to peak ceiling
        active_btn = ctk.CTkButton(
            self.history_scroll, text="⚡ Core_Session_Active", 
            fg_color=self.btn_bg, text_color=self.text_color, anchor="w",
            font=ctk.CTkFont(family="Courier" if self.current_theme_mode == "Jarvis" else "Arial", size=11, weight="bold")
        )
        active_btn.pack(fill="x", pady=2)
        
        # Display parsed past logs chronologically (newest at top)
        for s in reversed(sessions):
            # Fetch a compressed tech title from Gemini
            summary_label = cb.generate_topic_summary(s["first_query"])
            display_title = f"📁 {summary_label}"
            
            # Create interactive navigational button nodes inside the canvas frame
            btn = ctk.CTkButton(
                self.history_scroll, text=display_title, anchor="w",
                fg_color="transparent", text_color=self.text_color,
                font=ctk.CTkFont(size=11),
                command=lambda text=s["full_text"]: self.load_selected_session_text(text)
            )
            btn.pack(fill="x", pady=1)

    def load_selected_session_text(self, text_content):
        """Loads old chat content cleanly into the main screen textbox container."""
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.insert("1.0", f"=== ARCHIVED LOG ACCESS FRAME ===\n\n{text_content}\n")
        self.chat_display.configure(state="disabled")
        self.chat_display.see("1.0")

    # ==========================================
    # 🎨 THEME CONFIGURATIONS
    # ==========================================
    def apply_theme_colors(self):
        if self.current_theme_mode == "Jarvis":
            self.main_bg = "#0a0f1d"          
            self.sidebar_bg = "#060913"       
            self.chat_box_bg = "#0d1527"      
            self.text_color = "#67e8f9"       
            self.accent_color = "#22d3ee"     
            self.btn_bg = "#1e293b"
            self.btn_hover_color = "#0891b2"
        else:
            self.main_bg = "#1e1e2e"          
            self.sidebar_bg = "#181825"
            self.chat_box_bg = "#252538"
            self.text_color = "#cdd6f4"       
            self.accent_color = "#89b4fa"     
            self.btn_bg = "#313244"
            self.btn_hover_color = "#45475a"

    def update_ui_styles(self):
        self.apply_theme_colors()
        self.main_frame.configure(fg_color=self.main_bg)
        self.sidebar_frame.configure(fg_color=self.sidebar_bg)
        self.right_panel.configure(fg_color=self.sidebar_bg)
        self.chat_display.configure(fg_color=self.chat_box_bg, text_color=self.text_color)
        self.matrix_box.configure(fg_color=self.chat_box_bg, text_color=self.accent_color)
        self.entry_field.configure(fg_color=self.chat_box_bg, text_color=self.text_color)
        self.visualizer_canvas.configure(bg=self.chat_box_bg, highlightbackground=self.accent_color if self.current_theme_mode == "Jarvis" else self.btn_bg)
        self.graph_canvas.configure(bg=self.chat_box_bg, highlightbackground=self.accent_color if self.current_theme_mode == "Jarvis" else self.btn_bg)
        self.title_label.configure(text_color=self.accent_color)
        self.recents_label.configure(text_color=self.accent_color)
        self.telemetry_label.configure(text_color=self.accent_color)
        self.wave_label.configure(text_color=self.accent_color)
        
        font_fam = "Courier" if self.current_theme_mode == "Jarvis" else "Arial"
        self.chat_display.configure(font=ctk.CTkFont(family=font_fam, size=self.current_font_size))
        self.title_label.configure(font=ctk.CTkFont(family=font_fam, size=15, weight="bold"))

    # ==========================================
    # 📈 LIVE TELEMETRY SCIFI LOGIC HANDLERS
    # ==========================================
    def update_matrix_telemetry(self):
        expected_delay = (self.current_latency / 1000) + 0.45 
        metrics = [
            f"API_PING: {self.current_latency} ms",
            f"EXPECTED_DELAY: {expected_delay:.2f}s",
            f"CORE_TEMP: {random.randint(46, 62)}°C",
            f"MATRIX_LOAD: {random.randint(22, 54)}%",
            f"NET_FLUX: {random.uniform(3.4, 7.2):.1f} Gb/s",
            "STATUS: SECURE_CORE_RUNNING",
            f"ASYNC_THREADS: {threading.active_count()}",
            "API_GATEWAY: v1beta.ACTIVE"
        ]
        self.matrix_box.configure(state="normal")
        self.matrix_box.delete("1.0", "end")
        self.matrix_box.insert("1.0", "\n".join(metrics))
        self.matrix_box.configure(state="disabled")
        self.after(1200, self.update_matrix_telemetry)

    def animate_audio_visualizer(self):
        self.visualizer_canvas.delete("all")
        num_bars = 7
        bar_width = 8
        gap = 4
        for i in range(num_bars):
            bar_height = random.randint(18, 95) if self.is_speaking else random.randint(3, 14)
            x0 = 15 + (i * (bar_width + gap))
            y0 = 110 - bar_height
            x1 = x0 + bar_width
            y1 = 110
            self.visualizer_canvas.create_rectangle(x0, y0, x1, y1, fill=self.accent_color, outline="")
        self.after(80, self.animate_audio_visualizer)

    def draw_latency_graph(self):
        self.graph_canvas.delete("all")
        points = []
        width, height = 110, 110
        max_val = 600  
        step_x = width / (len(self.latency_history) - 1)
        
        for i, ms in enumerate(self.latency_history):
            x = i * step_x
            y = height - ((ms / max_val) * (height - 20)) - 10
            points.append((x, y))
            
        for i in range(len(points) - 1):
            self.graph_canvas.create_line(
                points[i][0], points[i][1], points[i+1][0], points[i+1][1],
                fill=self.accent_color if self.current_theme_mode == "Jarvis" else "#a7f3d0",
                width=2, smooth=True
            )
        self.graph_canvas.create_text(
            55, 100, text=f"{self.current_latency}ms", fill=self.text_color, font=ctk.CTkFont(family="Courier", size=10, weight="bold")
        )
        if not self.is_speaking:
            self.current_latency = max(180, min(self.current_latency + random.randint(-40, 40), 550))
            self.latency_history.pop(0)
            self.latency_history.append(self.current_latency)
        self.after(2000, self.draw_latency_graph)

    # ==========================================
    # ⚙️ SETTINGS WINDOW MODAL
    # ==========================================
    def open_settings_window(self):
        settings_win = ctk.CTkToplevel(self)
        settings_win.title("Terminal Configuration")
        settings_win.geometry("320x240")
        settings_win.resizable(False, False)
        settings_win.attributes("-topmost", True)  
        settings_win.configure(fg_color=self.sidebar_bg)

        title = ctk.CTkLabel(settings_win, text="⚙️ CONFIG PANEL", font=ctk.CTkFont(weight="bold", size=14), text_color=self.accent_color)
        title.pack(pady=15)

        theme_frame = ctk.CTkFrame(settings_win, fg_color="transparent")
        theme_frame.pack(fill="x", padx=20, pady=10)
        
        theme_lbl = ctk.CTkLabel(theme_frame, text="Interface Mode:", text_color=self.text_color)
        theme_lbl.pack(side="left")
        
        self.theme_switch = ctk.CTkSegmentedButton(
            theme_frame, values=["Jarvis", "Normal"],
            selected_color=self.accent_color, text_color="white" if self.current_theme_mode == "Normal" else "black",
            command=self.change_theme_mode
        )
        self.theme_switch.set(self.current_theme_mode)
        self.theme_switch.pack(side="right")

        font_frame = ctk.CTkFrame(settings_win, fg_color="transparent")
        font_frame.pack(fill="x", padx=20, pady=15)
        
        font_lbl = ctk.CTkLabel(font_frame, text="Matrix Text Size:", text_color=self.text_color)
        font_lbl.pack(side="left")

        btn_minus = ctk.CTkButton(font_frame, text="-", width=35, fg_color=self.btn_bg, text_color=self.text_color, command=lambda: self.adjust_font_scale(-2))
        btn_minus.pack(side="right", padx=2)
        
        btn_plus = ctk.CTkButton(font_frame, text="+", width=35, fg_color=self.btn_bg, text_color=self.text_color, command=lambda: self.adjust_font_scale(2))
        btn_plus.pack(side="right", padx=2)

    def change_theme_mode(self, mode_value):
        self.current_theme_mode = mode_value
        self.update_ui_styles()

    def adjust_font_scale(self, delta):
        self.current_font_size += delta
        self.current_font_size = max(10, min(self.current_font_size, 26))  
        font_fam = "Courier" if self.current_theme_mode == "Jarvis" else "Arial"
        self.chat_display.configure(font=ctk.CTkFont(family=font_fam, size=self.current_font_size))

    # ==========================================
    # ⚙️ CONSOLE ROUTINES
    # ==========================================
    def toggle_sidebar(self):
        if self.sidebar_hidden:
            self.sidebar_frame.grid()
            self.sidebar_hidden = False
        else:
            self.sidebar_frame.grid_remove()
            self.sidebar_hidden = True

    def clear_chat_display(self):
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.configure(state="disabled")
        cb.clear_log_file()
        
        # Clear sidebar items visually except for the active log stream tag
        for child in self.history_scroll.winfo_children():
            child.destroy()
        active_btn = ctk.CTkButton(self.history_scroll, text="⚡ Core_Session_Active", fg_color=self.btn_bg, text_color=self.text_color, anchor="w", font=ctk.CTkFont(size=12))
        active_btn.pack(fill="x", pady=2)
        
        self.display_message("SYSTEM", "Console buffer flushed and historical sessions wiped clean.")

    def display_message(self, sender, message):
        self.chat_display.configure(state="normal")
        self.chat_display.insert("end", f"[{sender}]: {message}\n\n")
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")

    def process_interaction(self, user_text):
        if not user_text.strip():
            return
            
        start_time = time.time()
        bot_reply = cb.get_ai_response(user_text)
        end_time = time.time()
        
        if bot_reply == "SHUTDOWN_SIGNAL":
            self.display_message("SYSTEM", "Deactivating primary cores. Goodbye.")
            self.is_speaking = True  
            cb.speak_text("Deactivating primary cores. Goodbye, sir.")
            self.is_speaking = False
            cb.log_conversation(user_text, "System Offline.")
            self.after(1000, self.destroy)  
            return  

        self.current_latency = int((end_time - start_time) * 1000)
        self.latency_history.pop(0)
        self.latency_history.append(self.current_latency)
        self.draw_latency_graph()

        self.display_message("Bot", bot_reply)
        cb.log_conversation(user_text, bot_reply)
        
        self.is_speaking = True  
        cb.speak_text(bot_reply) 
        self.is_speaking = False 

    def send_text_message(self):
        user_text = self.entry_field.get()
        if user_text.strip():
            self.display_message("USER", user_text)
            self.entry_field.delete(0, "end")
            threading.Thread(target=self.process_interaction, args=(user_text,), daemon=True).start()

    def start_voice_thread(self):
        threading.Thread(target=self.handle_voice_input, daemon=True).start()

    def handle_voice_input(self):
        self.mic_button.configure(text="RECORDING", state="disabled", fg_color="#ef4444")
        spoken_text = cb.speech_to_text()
        self.mic_button.configure(text="🎙️ AUDIO", state="normal", fg_color="#064e3b" if self.current_theme_mode == "Jarvis" else "#10b981")
        
        if spoken_text and not spoken_text.startswith("Error:"):
            self.display_message("USER (VOCAL)", spoken_text)
            self.process_interaction(spoken_text)

if __name__ == "__main__":
    app = JarvisChatbotGUI()
    app.mainloop()

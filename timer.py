import tkinter as tk
from tkinter import ttk
import re
import threading
import time
from typing import Dict, List, Optional, Tuple

class FloatingTimerWindow:
    """Individual floating timer window"""
    def __init__(self, root, timer_id: int, duration_ms: int, label: str):
        self.id = timer_id
        self.duration_ms = duration_ms
        self.remaining_ms = duration_ms
        self.label = label
        self.start_time = time.time()
        self.paused = False
        self.done = False
        self.alarm_played = False
        
        # Create independent window
        self.window = tk.Toplevel(root)
        self.window.title(f"⏱ {label or f'Timer {timer_id}'}")
        self.window.configure(bg='#0a0a0a')
        self.window.attributes('-topmost', True)  # Always on top
        self.window.geometry('280x120')
        
        # Prevent window from being destroyed when closed via X button
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        
        # Make window draggable
        self.window.bind('<Button-1>', self.start_drag)
        self.window.bind('<B1-Motion>', self.drag_motion)
        
        # Header with label and controls
        header = tk.Frame(self.window, bg='#1a1a1a', height=30)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        self.label_widget = tk.Label(header, text=label or f"Timer {timer_id}", 
                                     bg='#1a1a1a', fg='#00ff41', 
                                     font=('Consolas', 10, 'bold'), anchor='w')
        self.label_widget.pack(side='left', padx=10)
        
        # Control buttons
        btn_frame = tk.Frame(header, bg='#1a1a1a')
        btn_frame.pack(side='right', padx=5)
        
        self.pause_btn = tk.Button(btn_frame, text='⏸', bg='#2a2a2a', fg='#ffaa00',
                                   font=('Consolas', 10), bd=0, padx=5, pady=0,
                                   command=self.toggle_pause)
        self.pause_btn.pack(side='left', padx=2)
        
        self.close_btn = tk.Button(btn_frame, text='×', bg='#2a2a2a', fg='#ff4444',
                                   font=('Consolas', 12, 'bold'), bd=0, padx=5, pady=0,
                                   command=self.close)
        self.close_btn.pack(side='left', padx=2)
        
        # Timer display
        self.display = tk.Label(self.window, text='00:00:00', bg='#0a0a0a', fg='#00ff41',
                               font=('Consolas', 36, 'bold'))
        self.display.pack(expand=True, fill='both', pady=10)
        
        # Progress bar
        self.progress_canvas = tk.Canvas(self.window, height=6, bg='#0a0a0a', 
                                        highlightthickness=0)
        self.progress_canvas.pack(fill='x', padx=10, pady=(0, 10))
        
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        self.update_display()
        
    def start_drag(self, event):
        """Start dragging window"""
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        
    def drag_motion(self, event):
        """Handle window dragging"""
        x = self.window.winfo_x() + event.x - self.drag_start_x
        y = self.window.winfo_y() + event.y - self.drag_start_y
        self.window.geometry(f'+{x}+{y}')
        
    def update_display(self):
        """Update timer display with thermal color feedback"""
        try:
            if not self.window.winfo_exists():
                return
        except:
            return
            
        if self.paused:
            elapsed = 0
        else:
            elapsed = int((time.time() - self.start_time) * 1000)
            self.remaining_ms = max(0, self.duration_ms - elapsed)
        
        if self.remaining_ms <= 0 and not self.done:
            self.done = True
            self.display.config(text='DONE', fg='#ff0000', font=('Consolas', 32, 'bold'))
            self.window.configure(bg='#2a0000')
            self.progress_canvas.delete('all')
            self.progress_canvas.create_rectangle(0, 0, 500, 6, fill='#ff0000', outline='')
            
            # Play continuous alarm sound
            if not self.alarm_played:
                self.alarm_played = True
                self.start_continuous_alarm()
                # Flash the window multiple times
                self.flash_window(10)
            return
        
        # Calculate time components
        total_seconds = self.remaining_ms // 1000
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        # Format display
        if hours > 0:
            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            time_str = f"{minutes:02d}:{seconds:02d}"
        
        self.display.config(text=time_str)
        
        # Thermal color feedback (green -> yellow -> orange -> red)
        progress = self.remaining_ms / self.duration_ms
        if progress > 0.5:
            color = '#00ff41'  # Spring green
        elif progress > 0.25:
            color = '#ffff00'  # Yellow
        elif progress > 0.1:
            color = '#ff8800'  # Orange
        else:
            color = '#ff0000'  # Crimson
        
        self.display.config(fg=color)
        
        # Update progress bar
        self.progress_canvas.delete('all')
        bar_width = int(progress * 260)
        self.progress_canvas.create_rectangle(0, 0, bar_width, 6, fill=color, outline='')
    
    def start_continuous_alarm(self):
        """Start continuous alarm sound that repeats until window is closed"""
        def play_alarm_loop():
            import threading
            
            def alarm_thread():
                try:
                    import os
                    import sys
                    
                    # Play alarm continuously for 30 seconds or until window closed
                    for cycle in range(30):  # 30 cycles = ~30 seconds
                        if not hasattr(self, 'window') or not self.window.winfo_exists():
                            break
                            
                        if sys.platform == 'win32':
                            import winsound
                            # Classic alarm pattern: beep-beep-beep (ascending)
                            winsound.Beep(800, 200)   # Lower tone
                            time.sleep(0.1)
                            winsound.Beep(1000, 200)  # Mid tone
                            time.sleep(0.1)
                            winsound.Beep(1200, 300)  # High tone
                            time.sleep(0.5)
                        elif sys.platform == 'darwin':  # macOS
                            # Play alarm sound repeatedly
                            os.system('afplay /System/Library/Sounds/Funk.aiff &')
                            time.sleep(1.0)
                        else:  # Linux
                            # Try multiple sound options
                            os.system('paplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga 2>/dev/null || paplay /usr/share/sounds/freedesktop/stereo/complete.oga 2>/dev/null || (beep -f 800 -l 200 && beep -f 1000 -l 200 && beep -f 1200 -l 300) 2>/dev/null || echo -e "\a"')
                            time.sleep(1.0)
                except Exception as e:
                    # Fallback to terminal bell
                    print('\a')
            
            # Run alarm in separate thread so it doesn't block
            alarm_thread_obj = threading.Thread(target=alarm_thread, daemon=True)
            alarm_thread_obj.start()
        
        play_alarm_loop()
    
    def flash_window(self, count):
        """Flash the window to get attention"""
        def flash(n):
            if n > 0:
                try:
                    if self.window and self.window.winfo_exists():
                        current_bg = self.window.cget('bg')
                        new_bg = '#ff0000' if current_bg == '#2a0000' else '#2a0000'
                        self.window.configure(bg=new_bg)
                        self.window.after(200, lambda: flash(n - 1))
                except:
                    pass
        
        flash(count * 2)  # Multiply by 2 for on/off cycles
    
    def extend(self, additional_ms: int):
        """Extend timer duration"""
        self.duration_ms += additional_ms
        self.remaining_ms += additional_ms
        
    def reduce(self, reduction_ms: int):
        """Reduce timer duration"""
        self.duration_ms = max(0, self.duration_ms - reduction_ms)
        self.remaining_ms = max(0, self.remaining_ms - reduction_ms)
        
    def set_duration(self, new_duration_ms: int):
        """Set new duration"""
        elapsed = int((time.time() - self.start_time) * 1000)
        self.duration_ms = new_duration_ms
        self.remaining_ms = max(0, new_duration_ms - elapsed)
    
    def reset(self):
        """Reset timer to original duration"""
        self.start_time = time.time()
        self.remaining_ms = self.duration_ms
        self.done = False
        self.window.configure(bg='#0a0a0a')
        
    def toggle_pause(self):
        """Pause/resume timer"""
        self.paused = not self.paused
        if self.paused:
            self.pause_btn.config(text='▶', fg='#00ff41')
        else:
            self.pause_btn.config(text='⏸', fg='#ffaa00')
            self.start_time = time.time() - (self.duration_ms - self.remaining_ms) / 1000
    
    def close(self):
        """Close and destroy window"""
        try:
            if self.window and self.window.winfo_exists():
                self.window.destroy()
        except:
            pass


class CognitiveCommandCenter:
    """The brain - ultra-intelligent autonomous reasoning engine"""
    def __init__(self, root):
        self.root = root
        self.registry: Dict[int, FloatingTimerWindow] = {}
        self.next_id = 0
        self.last_command = None
        self.last_created_ids = []
        self.update_thread = None
        self.running = True
        
    def parse_time(self, value: int, unit: str) -> int:
        """Convert time value and unit to milliseconds"""
        multipliers = {'s': 1000, 'sec': 1000, 'second': 1000, 'seconds': 1000,
                      'm': 60000, 'min': 60000, 'minute': 60000, 'minutes': 60000,
                      'h': 3600000, 'hr': 3600000, 'hour': 3600000, 'hours': 3600000}
        return value * multipliers.get(unit.lower(), 1000)
    
    def extract_time_value(self, text: str) -> Optional[Tuple[int, str]]:
        """Extract time value from natural language"""
        patterns = [
            r'(\d+)\s*(s|sec|second|seconds|m|min|minute|minutes|h|hr|hour|hours)\b',
            r'(\d+)\s*([smh])\b'
        ]
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1)), match.group(2)
        return None
    
    def create_timer(self, duration_ms: int, label: str = '') -> int:
        """Create a single floating timer window"""
        timer_id = self.next_id
        self.next_id += 1
        
        timer = FloatingTimerWindow(self.root, timer_id, duration_ms, label)
        self.registry[timer_id] = timer
        self.last_created_ids.append(timer_id)
        
        return timer_id
    
    def create_multiple_timers(self, count: int, duration_ms: int, base_label: str = ''):
        """Create multiple identical timers"""
        created = []
        for i in range(count):
            label = f"{base_label} {i+1}" if base_label else f"Timer {i+1}"
            timer_id = self.create_timer(duration_ms, label)
            created.append(timer_id)
        self.last_created_ids = created
    
    def create_sequence(self, start: int, start_unit: str, end: int, 
                       end_unit: str, step: int, step_unit: str):
        """Create arithmetic sequence of timers"""
        start_ms = self.parse_time(start, start_unit)
        end_ms = self.parse_time(end, end_unit)
        step_ms = self.parse_time(step, step_unit)
        
        created = []
        current = start_ms
        while current <= end_ms:
            minutes = current // 60000
            seconds = (current % 60000) // 1000
            if minutes > 0 and seconds > 0:
                label = f"{minutes}m {seconds}s"
            elif minutes > 0:
                label = f"{minutes}m"
            else:
                label = f"{seconds}s"
            timer_id = self.create_timer(current, label)
            created.append(timer_id)
            current += step_ms
        
        self.last_created_ids = created
    
    def correct_last(self, new_duration_ms: int, new_label: str):
        """Correction loop - replace last created timer(s)"""
        if self.last_created_ids:
            for timer_id in self.last_created_ids:
                if timer_id in self.registry:
                    self.registry[timer_id].close()
                    del self.registry[timer_id]
            
            self.last_created_ids = []
            self.create_timer(new_duration_ms, new_label)
    
    def find_timers(self, search: str) -> List[int]:
        """Find timers by fuzzy matching (returns all matches)"""
        search = search.lower()
        matches = []
        
        # Try exact match first
        for tid, timer in self.registry.items():
            if search == timer.label.lower():
                return [tid]
        
        # Fuzzy match
        for tid, timer in self.registry.items():
            if search in timer.label.lower() or timer.label.lower() in search:
                matches.append(tid)
        
        return matches
    
    def get_by_ordinal(self, ordinal_text: str) -> Optional[int]:
        """Get timer by position or ordinal word"""
        ordinal_map = {
            'first': 1, '1st': 1,
            'second': 2, '2nd': 2,
            'third': 3, '3rd': 3,
            'fourth': 4, '4th': 4,
            'fifth': 5, '5th': 5,
            'sixth': 6, '6th': 6,
            'seventh': 7, '7th': 7,
            'eighth': 8, '8th': 8,
            'ninth': 9, '9th': 9,
            'tenth': 10, '10th': 10,
            'last': len(self.registry)
        }
        
        ordinal = ordinal_map.get(ordinal_text.lower())
        if ordinal and 1 <= ordinal <= len(self.registry):
            return list(self.registry.keys())[ordinal - 1]
        
        # Try direct number
        try:
            num = int(ordinal_text)
            if 1 <= num <= len(self.registry):
                return list(self.registry.keys())[num - 1]
        except ValueError:
            pass
        
        return None
    
    def extend_timers(self, timer_ids: List[int], additional_ms: int):
        """Extend multiple timers"""
        for tid in timer_ids:
            if tid in self.registry:
                self.registry[tid].extend(additional_ms)
    
    def reduce_timers(self, timer_ids: List[int], reduction_ms: int):
        """Reduce multiple timers"""
        for tid in timer_ids:
            if tid in self.registry:
                self.registry[tid].reduce(reduction_ms)
    
    def set_timer_duration(self, timer_ids: List[int], new_duration_ms: int):
        """Set new duration for timers"""
        for tid in timer_ids:
            if tid in self.registry:
                self.registry[tid].set_duration(new_duration_ms)
    
    def reset_timers(self, timer_ids: List[int]):
        """Reset timers to start"""
        for tid in timer_ids:
            if tid in self.registry:
                self.registry[tid].reset()
    
    def pause_timers(self, timer_ids: List[int]):
        """Pause timers"""
        for tid in timer_ids:
            if tid in self.registry:
                if not self.registry[tid].paused:
                    self.registry[tid].toggle_pause()
    
    def resume_timers(self, timer_ids: List[int]):
        """Resume timers"""
        for tid in timer_ids:
            if tid in self.registry:
                if self.registry[tid].paused:
                    self.registry[tid].toggle_pause()
    
    def close_timers(self, timer_ids: List[int]):
        """Close specific timers"""
        for tid in timer_ids:
            if tid in self.registry:
                self.registry[tid].close()
                del self.registry[tid]
    
    def clear_expired(self):
        """Remove all completed timers"""
        expired = [tid for tid, timer in self.registry.items() if timer.done]
        for tid in expired:
            self.registry[tid].close()
            del self.registry[tid]
        return len(expired)
    
    def clear_all(self):
        """Nuclear option - clear everything"""
        count = len(self.registry)
        for timer in list(self.registry.values()):
            timer.close()
        self.registry.clear()
        return count
    
    def process_command(self, cmd: str) -> str:
        """Ultra-intelligent natural language processing engine"""
        cmd = cmd.strip()
        if not cmd:
            return "Ready for command"
        
        lower = cmd.lower()
        
        # === CORRECTION PATTERNS ===
        correction_keywords = ['wait', 'no', 'actually', 'sorry', 'oops', 'mistake']
        if any(word in lower.split()[:2] for word in correction_keywords):
            time_info = self.extract_time_value(lower)
            if time_info and self.last_created_ids:
                val, unit = time_info
                self.correct_last(self.parse_time(val, unit), f"{val}{unit}")
                return f"✓ Corrected to {val}{unit}"
        
        # "not X, Y" or "not X, I mean Y"
        match = re.search(r'not\s+(\d+)([smh])[,\s]+(i mean |)(\d+)([smh])', lower)
        if match:
            new_val, new_unit = int(match.group(4)), match.group(5)
            self.correct_last(self.parse_time(new_val, new_unit), f"{new_val}{new_unit}")
            return f"✓ Corrected to {new_val}{new_unit}"
        
        # === BATCH CREATION ===
        # "X timers of Y duration" or "create X Y timers"
        match = re.search(r'(\d+)\s+(?:timers?\s+(?:of|for|at)|)[\s]*(\d+)([smh])', lower)
        if match and 'timer' in lower:
            count, val, unit = int(match.group(1)), int(match.group(2)), match.group(3)
            label_match = re.search(r'(?:for|called|named)\s+([a-zA-Z0-9\s]+)', cmd)
            base_label = label_match.group(1).strip() if label_match else ''
            self.create_multiple_timers(count, self.parse_time(val, unit), base_label)
            return f"✓ Created {count} floating timers of {val}{unit}"
        
        # Sequence: "from X to Y every/with Z" or "X to Y by Z"
        seq_patterns = [
            r'(?:from\s+)?(\d+)([smh])\s+to\s+(\d+)([smh])\s+(?:every|with|by|step)\s+(\d+)([smh])',
            r'(\d+)([smh])\s*-\s*(\d+)([smh])\s+(?:every|with|by)\s+(\d+)([smh])'
        ]
        for pattern in seq_patterns:
            match = re.search(pattern, lower)
            if match:
                start, s_unit = int(match.group(1)), match.group(2)
                end, e_unit = int(match.group(3)), match.group(4)
                step, st_unit = int(match.group(5)), match.group(6)
                self.create_sequence(start, s_unit, end, e_unit, step, st_unit)
                count = len(self.last_created_ids)
                return f"✓ Deployed sequence: {count} floating timers from {start}{s_unit} to {end}{e_unit}"
        
        # === TARGET IDENTIFICATION ===
        target_ids = []
        target_name = ''
        
        # Check for "all" keyword
        if re.search(r'\ball\b', lower):
            target_ids = list(self.registry.keys())
            target_name = 'all timers'
        # Check for ordinal references
        elif ordinal_match := re.search(r'\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|last|\d+(?:st|nd|rd|th)?)\b', lower):
            ordinal = ordinal_match.group(1)
            tid = self.get_by_ordinal(ordinal)
            if tid:
                target_ids = [tid]
                target_name = f"{ordinal} timer"
        # Check for "last X" pattern
        elif last_match := re.search(r'last\s+(\d+)', lower):
            count = int(last_match.group(1))
            all_ids = list(self.registry.keys())
            target_ids = all_ids[-count:] if count <= len(all_ids) else all_ids
            target_name = f"last {count} timers"
        # Check for label-based search
        else:
            # Extract potential label after common prepositions
            label_patterns = [
                r'(?:the\s+)?(.+?)\s+(?:timer|timers)\b',
                r'(?:called|named)\s+([a-zA-Z0-9\s]+)',
            ]
            for pattern in label_patterns:
                if label_match := re.search(pattern, lower):
                    search_term = label_match.group(1).strip()
                    # Exclude command keywords
                    exclude = ['extend', 'reduce', 'set', 'pause', 'resume', 'close', 'kill', 'reset', 'add', 'subtract']
                    if search_term and search_term not in exclude:
                        target_ids = self.find_timers(search_term)
                        if target_ids:
                            target_name = search_term
                            break
        
        # === MODIFICATION ACTIONS ===
        # Extend/Add time
        if any(word in lower for word in ['extend', 'add', 'increase', 'plus']):
            time_info = self.extract_time_value(lower)
            if time_info and target_ids:
                val, unit = time_info
                self.extend_timers(target_ids, self.parse_time(val, unit))
                return f"✓ Extended {target_name or str(len(target_ids)) + ' timers'} by {val}{unit}"
            elif time_info:
                val, unit = time_info
                self.extend_timers(self.last_created_ids, self.parse_time(val, unit))
                return f"✓ Extended last created timers by {val}{unit}"
        
        # Reduce/Subtract time
        if any(word in lower for word in ['reduce', 'subtract', 'decrease', 'minus', 'shorten']):
            time_info = self.extract_time_value(lower)
            if time_info and target_ids:
                val, unit = time_info
                self.reduce_timers(target_ids, self.parse_time(val, unit))
                return f"✓ Reduced {target_name or str(len(target_ids)) + ' timers'} by {val}{unit}"
        
        # Set to specific duration
        if any(word in lower for word in ['set', 'change']) and 'to' in lower:
            time_info = self.extract_time_value(lower)
            if time_info and target_ids:
                val, unit = time_info
                self.set_timer_duration(target_ids, self.parse_time(val, unit))
                return f"✓ Set {target_name or str(len(target_ids)) + ' timers'} to {val}{unit}"
        
        # Reset timers
        if 'reset' in lower:
            if target_ids:
                self.reset_timers(target_ids)
                return f"✓ Reset {target_name or str(len(target_ids)) + ' timers'}"
            elif self.registry:
                self.reset_timers(list(self.registry.keys()))
                return f"✓ Reset all {len(self.registry)} timers"
        
        # Pause timers
        if 'pause' in lower or 'stop' in lower:
            if target_ids:
                self.pause_timers(target_ids)
                return f"✓ Paused {target_name or str(len(target_ids)) + ' timers'}"
            elif self.registry:
                self.pause_timers(list(self.registry.keys()))
                return f"✓ Paused all timers"
        
        # Resume timers
        if 'resume' in lower or 'continue' in lower or 'unpause' in lower:
            if target_ids:
                self.resume_timers(target_ids)
                return f"✓ Resumed {target_name or str(len(target_ids)) + ' timers'}"
            elif self.registry:
                self.resume_timers(list(self.registry.keys()))
                return f"✓ Resumed all timers"
        
        # Close/Kill/Delete
        if any(word in lower for word in ['close', 'kill', 'delete', 'remove']):
            if target_ids:
                count = len(target_ids)
                self.close_timers(target_ids)
                return f"✓ Closed {target_name or str(count) + ' timers'}"
        
        # Clear expired/done
        if 'clear' in lower and any(word in lower for word in ['expired', 'done', 'finished', 'completed']):
            count = self.clear_expired()
            return f"✓ Cleared {count} expired timers"
        
        # Clear/Delete all
        if ('clear' in lower or 'delete' in lower) and 'all' in lower:
            count = self.clear_all()
            return f"✓ Cleared all {count} timers"
        
        # === SIMPLE TIMER START ===
        time_info = self.extract_time_value(cmd)
        if time_info:
            val, unit = time_info
            # Extract label if provided
            label_match = re.search(r'(?:for|called|named)\s+([a-zA-Z0-9\s]+)', cmd)
            label = label_match.group(1).strip() if label_match else f"{val}{unit}"
            
            # Check for multiple timer creation
            count_match = re.search(r'(\d+)\s+(?:of|x)', lower)
            if count_match:
                count = int(count_match.group(1))
                self.create_multiple_timers(count, self.parse_time(val, unit), label)
                return f"✓ Created {count} x {val}{unit} floating timers"
            else:
                self.create_timer(self.parse_time(val, unit), label)
                return f"✓ Started {val}{unit} floating timer"
        
        # === STATUS QUERY ===
        if any(word in lower for word in ['how many', 'count', 'status', 'list']):
            active = sum(1 for t in self.registry.values() if not t.done)
            done = sum(1 for t in self.registry.values() if t.done)
            return f"Status: {active} active, {done} completed, {len(self.registry)} total"
        
        return "Command understood. Try: '5m', '3 timers of 10m', 'extend work by 5m', 'pause all'"
    
    def update_loop(self):
        """Background update thread"""
        while self.running:
            try:
                for timer in list(self.registry.values()):
                    try:
                        if timer.window and timer.window.winfo_exists():
                            timer.update_display()
                    except:
                        pass
                time.sleep(0.1)
            except:
                pass
    
    def start(self):
        """Start the command center"""
        self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
        self.update_thread.start()
    
    def shutdown(self):
        """Clean shutdown"""
        self.running = False
        for timer in list(self.registry.values()):
            timer.close()


def terminal_interface():
    """Pure terminal interface - commands only"""
    print("=" * 70)
    print("⬢ AUTONOMOUS COGNITIVE COMMAND CENTER")
    print("⬢ TERMINAL INTERFACE - ULTRA-INTELLIGENT TIMER CONTROL")
    print("=" * 70)
    print("\nFloating timer windows will appear separately - drag them to your tasks!")
    print("\nExamples:")
    print("  5m                          → Start 5 minute timer")
    print("  3 timers of 10m for sprint  → Create 3 sprint timers")
    print("  from 1m to 10m every 1m     → Sequence of 10 timers")
    print("  extend work by 5m           → Add 5 minutes to work timer")
    print("  pause all                   → Pause all timers")
    print("  kill the first one          → Close first timer")
    print("  status                      → Show timer count")
    print("  exit                        → Quit")
    print("=" * 70)
    
    # Initialize root window for tkinter
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    
    # Create the brain
    brain = CognitiveCommandCenter(root)
    brain.start()
    
    print("\n✓ System ready. Awaiting commands...\n")
    
    def process_terminal_input():
        """Process terminal input in main thread"""
        try:
            cmd = input("CMD> ").strip()
            
            if cmd.lower() in ['exit', 'quit', 'q']:
                print("\n⬢ Shutting down command center...")
                brain.shutdown()
                root.quit()
                return
            
            if cmd:
                response = brain.process_command(cmd)
                print(f"▸ {response}\n")
            
            # Schedule next input
            root.after(100, process_terminal_input)
                
        except (EOFError, KeyboardInterrupt):
            print("\n\n⬢ Shutting down command center...")
            brain.shutdown()
            root.quit()
    
    # Start terminal input processing
    root.after(100, process_terminal_input)
    
    # Run the tkinter main loop (required for windows to update)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        brain.shutdown()


if __name__ == '__main__':
    terminal_interface()
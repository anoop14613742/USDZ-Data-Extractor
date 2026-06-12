#!/usr/bin/env python3
"""
USDZ Data Extractor - GUI Version
A user-friendly graphical interface for extracting dimensions from USDZ files
"""

import os
import csv
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
from pathlib import Path
from threading import Thread
import queue

try:
    import pxr.Usd as Usd
    import pxr.UsdGeom as UsdGeom
except ImportError:
    print("Warning: USD libraries not installed. Install with: pip install usd-core")


class USDAExtractorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("USDZ Data Extractor")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Queue for thread communication
        self.queue = queue.Queue()
        
        # Variables
        self.usdz_file_path = tk.StringVar()
        self.output_folder = tk.StringVar(value=os.path.expanduser("~"))
        self.is_processing = False
        
        # Create GUI elements
        self.create_widgets()
        
        # Check queue periodically
        self.check_queue()
    
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="USDZ Data Extractor", 
                                font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # File Selection Section
        file_frame = ttk.LabelFrame(main_frame, text="1. Select USDZ File", padding="10")
        file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="USDZ File:").grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Entry(file_frame, textvariable=self.usdz_file_path, state='readonly').grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(file_frame, text="Browse", command=self.select_usdz_file).grid(
            row=0, column=2, padx=5)
        
        # Output Folder Section
        output_frame = ttk.LabelFrame(main_frame, text="2. Select Output Folder", padding="10")
        output_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Output Folder:").grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Entry(output_frame, textvariable=self.output_folder, state='readonly').grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(output_frame, text="Browse", command=self.select_output_folder).grid(
            row=0, column=2, padx=5)
        
        # Options Section
        options_frame = ttk.LabelFrame(main_frame, text="3. Options", padding="10")
        options_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.include_walls_var = tk.BooleanVar(value=True)
        self.include_furniture_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(options_frame, text="Include walls in export", 
                       variable=self.include_walls_var).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Include furniture", 
                       variable=self.include_furniture_var).grid(row=1, column=0, sticky=tk.W)
        
        # Control Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=10)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)
        
        self.extract_button = ttk.Button(button_frame, text="Extract Data", 
                                        command=self.start_extraction)
        self.extract_button.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Button(button_frame, text="Open Output Folder", 
                  command=self.open_output_folder).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Button(button_frame, text="Clear Log", 
                  command=self.clear_log).grid(row=0, column=2, sticky=(tk.W, tk.E), padx=5)
        
        # Output/Logging Section
        log_frame = ttk.LabelFrame(main_frame, text="4. Extraction Log", padding="10")
        log_frame.grid(row=6, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, state='disabled')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure tags for log colors
        self.log_text.tag_configure("info", foreground="black")
        self.log_text.tag_configure("success", foreground="green")
        self.log_text.tag_configure("warning", foreground="orange")
        self.log_text.tag_configure("error", foreground="red")
        self.log_text.tag_configure("header", foreground="blue", font=("Helvetica", 10, "bold"))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=7, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready", relief=tk.SUNKEN)
        self.status_label.grid(row=8, column=0, sticky=(tk.W, tk.E), pady=5)
    
    def log_message(self, message, tag="info"):
        """Add message to log"""
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def select_usdz_file(self):
        """Open file dialog to select USDZ file"""
        file_path = filedialog.askopenfilename(
            title="Select USDZ File",
            filetypes=[("USDZ files", "*.usdz"), ("All files", "*.*")]
        )
        if file_path:
            self.usdz_file_path.set(file_path)
            self.log_message(f"Selected file: {file_path}", "info")
    
    def select_output_folder(self):
        """Open folder dialog to select output folder"""
        folder_path = filedialog.askdirectory(title="Select Output Folder")
        if folder_path:
            self.output_folder.set(folder_path)
            self.log_message(f"Output folder: {folder_path}", "info")
    
    def start_extraction(self):
        """Start extraction in separate thread"""
        if not self.usdz_file_path.get():
            messagebox.showerror("Error", "Please select a USDZ file first")
            return
        
        if not os.path.exists(self.usdz_file_path.get()):
            messagebox.showerror("Error", "Selected file does not exist")
            return
        
        self.is_processing = True
        self.extract_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Processing...")
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
        
        # Start extraction in separate thread
        thread = Thread(target=self.extraction_worker)
        thread.daemon = True
        thread.start()
    
    def extraction_worker(self):
        """Worker thread for extraction"""
        try:
            usdz_file = self.usdz_file_path.get()
            output_folder = self.output_folder.get()
            
            # Generate output filename
            base_name = Path(usdz_file).stem
            output_csv = os.path.join(output_folder, f"{base_name}_data.csv")
            
            self.queue.put(("log", f"Processing: {usdz_file}\n{'='*50}", "header"))
            
            # Extract data
            extracted_data = self.extract_usdz_data(usdz_file)
            
            # Log summary
            self.queue.put(("log", f"\nExtraction Summary:", "header"))
            self.queue.put(("log", f"Windows found: {len(extracted_data['windows'])}", "info"))
            self.queue.put(("log", f"Doors found: {len(extracted_data['doors'])}", "info"))
            self.queue.put(("log", f"Walls found: {len(extracted_data['walls'])}", "info"))
            
            if extracted_data['windows']:
                self.queue.put(("log", f"\nWindow Details:", "info"))
                for i, window in enumerate(extracted_data['windows'], 1):
                    facing = self.extract_window_facing_direction(window, extracted_data)
                    area = window['width'] * window['height']
                    msg = f"  Window {i}: Width={window['width']:.3f}m, Height={window['height']:.3f}m, Area={area:.2f}m², Facing={facing}"
                    self.queue.put(("log", msg, "info"))
            
            if extracted_data['doors']:
                self.queue.put(("log", f"\nDoor Details:", "info"))
                for i, door in enumerate(extracted_data['doors'], 1):
                    area = door['width'] * door['height']
                    msg = f"  Door {i}: Width={door['width']:.3f}m, Height={door['height']:.3f}m, Area={area:.2f}m²"
                    self.queue.put(("log", msg, "info"))
            
            # Export to CSV
            self.export_to_csv(extracted_data, output_csv)
            self.queue.put(("log", f"\nData exported to: {output_csv}", "success"))
            self.queue.put(("log", "Extraction complete!", "success"))
            
            self.queue.put(("status", "Complete", "success"))
            
        except Exception as e:
            self.queue.put(("log", f"Error: {str(e)}", "error"))
            self.queue.put(("status", "Error occurred", "error"))
    
    def extract_usdz_data(self, usdz_file_path):
        """Extract geometric data from USDZ file"""
        
        extracted_data = {
            'windows': [],
            'doors': [],
            'walls': [],
            'floor_height': None,
            'room_dimensions': {},
            'metadata': {}
        }
        
        try:
            stage = Usd.Stage.Open(usdz_file_path)
            
            if not stage:
                raise Exception(f"Could not open {usdz_file_path}")
            
            self.queue.put(("log", f"Successfully opened: {usdz_file_path}", "info"))
            
            # Traverse the scene graph
            self.traverse_prim(stage.GetPseudoRoot(), extracted_data)
            
        except Exception as e:
            self.queue.put(("log", f"Error processing USDZ: {e}", "error"))
        
        return extracted_data
    
    def traverse_prim(self, prim, extracted_data, depth=0):
        """Recursively traverse USD primitives"""
        
        try:
            prim_path = prim.GetPath()
            prim_type = prim.GetTypeName()
            prim_name = str(prim_path).lower()
            
            # Get geometric bounds
            try:
                bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
                bounds = bbox_cache.ComputeWorldBound(prim)
                range_obj = bounds.GetRange()
                
                if not range_obj.IsEmpty():
                    min_pt = range_obj.GetMin()
                    max_pt = range_obj.GetMax()
                    
                    width = abs(max_pt[0] - min_pt[0])
                    height = abs(max_pt[2] - min_pt[2])
                    depth_val = abs(max_pt[1] - min_pt[1])
                    
                    # Classify prims
                    if 'window' in prim_name:
                        extracted_data['windows'].append({
                            'name': str(prim_path),
                            'width': round(width, 3),
                            'height': round(height, 3),
                            'depth': round(depth_val, 3),
                            'position': {
                                'x': round(min_pt[0], 3),
                                'y': round(min_pt[1], 3),
                                'z': round(min_pt[2], 3)
                            }
                        })
                        self.queue.put(("log", f"Found window: {prim_path} - W:{width:.2f} H:{height:.2f}", "info"))
                    
                    elif 'door' in prim_name:
                        extracted_data['doors'].append({
                            'name': str(prim_path),
                            'width': round(width, 3),
                            'height': round(height, 3),
                            'position': {
                                'x': round(min_pt[0], 3),
                                'y': round(min_pt[1], 3),
                                'z': round(min_pt[2], 3)
                            }
                        })
                        self.queue.put(("log", f"Found door: {prim_path} - W:{width:.2f} H:{height:.2f}", "info"))
                    
                    elif 'wall' in prim_name or 'floor' in prim_name:
                        extracted_data['walls'].append({
                            'name': str(prim_path),
                            'width': round(width, 3),
                            'height': round(height, 3),
                            'depth': round(depth_val, 3)
                        })
            
            except:
                pass
            
            # Process children
            for child in prim.GetChildren():
                self.traverse_prim(child, extracted_data, depth + 1)
        
        except:
            pass
    
    def extract_window_facing_direction(self, window_data, stage_data):
        """Estimate window facing direction"""
        
        x = window_data['position']['x']
        y = window_data['position']['y']
        
        if abs(x) > abs(y):
            return "East" if x > 0 else "West"
        else:
            return "North" if y > 0 else "South"
    
    def export_to_csv(self, extracted_data, output_file):
        """Export extracted data to CSV file"""
        
        try:
            with open(output_file, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow(['Data Type', 'Name', 'Width (m)', 'Height (m)', 'Depth (m)', 
                               'Position X', 'Position Y', 'Position Z', 'Facing Direction', 'Area (m²)'])
                
                # Write windows
                for window in extracted_data['windows']:
                    area = round(window['width'] * window['height'], 3)
                    facing = self.extract_window_facing_direction(window, extracted_data)
                    writer.writerow([
                        'Window',
                        window['name'],
                        window['width'],
                        window['height'],
                        window.get('depth', ''),
                        window['position']['x'],
                        window['position']['y'],
                        window['position']['z'],
                        facing,
                        area
                    ])
                
                # Write doors
                for door in extracted_data['doors']:
                    area = round(door['width'] * door['height'], 3)
                    writer.writerow([
                        'Door',
                        door['name'],
                        door['width'],
                        door['height'],
                        '',
                        door['position']['x'],
                        door['position']['y'],
                        door['position']['z'],
                        'N/A',
                        area
                    ])
                
                # Write walls
                for wall in extracted_data['walls']:
                    area = round(wall['width'] * wall['height'], 3)
                    writer.writerow([
                        'Wall',
                        wall['name'],
                        wall['width'],
                        wall['height'],
                        wall.get('depth', ''),
                        '',
                        '',
                        '',
                        'N/A',
                        area
                    ])
        
        except Exception as e:
            self.queue.put(("log", f"Error exporting CSV: {e}", "error"))
    
    def open_output_folder(self):
        """Open output folder in file explorer"""
        folder = self.output_folder.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showerror("Error", "Output folder does not exist")
    
    def clear_log(self):
        """Clear the log text"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    def check_queue(self):
        """Check queue for messages from worker thread"""
        try:
            while True:
                message_type, content, *extra = self.queue.get_nowait()
                
                if message_type == "log":
                    tag = extra[0] if extra else "info"
                    self.log_message(content, tag)
                
                elif message_type == "status":
                    status = content
                    self.status_label.config(text=status)
                    
                    if status == "Complete":
                        self.progress.stop()
                        self.extract_button.config(state='normal')
                        self.is_processing = False
                        messagebox.showinfo("Success", "Extraction completed successfully!")
        
        except queue.Empty:
            pass
        
        # Check queue again after 100ms
        self.root.after(100, self.check_queue)


def main():
    """Main function"""
    root = tk.Tk()
    app = USDAExtractorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

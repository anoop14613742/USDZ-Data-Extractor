#!/usr/bin/env python3
"""
USDZ Data Extractor - Master GUI Application
Unified interface for all extraction modes:
- Basic extraction (windows, doors, walls)
- Advanced building analysis (external vs party walls)
- Building part separation (Main, Extension 1, etc.)
"""

import os
import csv
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
from pathlib import Path
from threading import Thread
import queue
from collections import defaultdict

try:
    import pxr.Usd as Usd
    import pxr.UsdGeom as UsdGeom
except ImportError:
    print("Warning: USD libraries not installed. Install with: pip install usd-core")


class MasterUSDAExtractor:
    def __init__(self, root):
        self.root = root
        self.root.title("USDZ Building Analysis Tool")
        self.root.geometry("1000x750")
        self.root.resizable(True, True)
        
        # Queue for thread communication
        self.queue = queue.Queue()
        
        # Variables
        self.usdz_file_path = tk.StringVar()
        self.output_folder = tk.StringVar(value=os.path.expanduser("~"))
        self.analysis_mode = tk.StringVar(value="advanced")
        self.is_processing = False
        
        # Create GUI
        self.create_widgets()
        self.check_queue()
    
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="USDZ Building Analysis Tool", 
                                font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # File Selection
        file_frame = ttk.LabelFrame(main_frame, text="1. Select USDZ File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="File:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(file_frame, textvariable=self.usdz_file_path, state='readonly').grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(file_frame, text="Browse", command=self.select_usdz_file).grid(row=0, column=2)
        
        # Output Folder
        output_frame = ttk.LabelFrame(main_frame, text="2. Output Folder", padding="10")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Folder:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(output_frame, textvariable=self.output_folder, state='readonly').grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(output_frame, text="Browse", command=self.select_output_folder).grid(row=0, column=2)
        
        # Analysis Mode
        mode_frame = ttk.LabelFrame(main_frame, text="3. Analysis Mode", padding="10")
        mode_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Radiobutton(mode_frame, text="Advanced: Separate building parts with wall classification", 
                       variable=self.analysis_mode, value="advanced").pack(anchor=tk.W)
        ttk.Radiobutton(mode_frame, text="Basic: Extract windows, doors, walls only", 
                       variable=self.analysis_mode, value="basic").pack(anchor=tk.W)
        
        # Control Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)
        
        self.extract_button = ttk.Button(button_frame, text="▶ Extract Data", 
                                        command=self.start_extraction)
        self.extract_button.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Button(button_frame, text="📁 Open Folder", 
                  command=self.open_output_folder).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Button(button_frame, text="🗑 Clear Log", 
                  command=self.clear_log).grid(row=0, column=2, sticky=(tk.W, tk.E), padx=5)
        
        # Log
        log_frame = ttk.LabelFrame(main_frame, text="4. Extraction Log", padding="10")
        log_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=18, state='disabled', 
                                                 font=("Courier", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.log_text.tag_configure("info", foreground="black")
        self.log_text.tag_configure("success", foreground="green", font=("Courier", 9, "bold"))
        self.log_text.tag_configure("warning", foreground="orange")
        self.log_text.tag_configure("error", foreground="red", font=("Courier", 9, "bold"))
        self.log_text.tag_configure("header", foreground="blue", font=("Courier", 10, "bold"))
        
        # Progress
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Ready", relief=tk.SUNKEN, 
                                     font=("Helvetica", 9))
        self.status_label.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E))
    
    def log_message(self, message, tag="info"):
        """Add message to log"""
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def select_usdz_file(self):
        """Open file dialog"""
        file_path = filedialog.askopenfilename(
            title="Select USDZ File",
            filetypes=[("USDZ files", "*.usdz"), ("All files", "*.*")]
        )
        if file_path:
            self.usdz_file_path.set(file_path)
            self.log_message(f"Selected: {Path(file_path).name}", "info")
    
    def select_output_folder(self):
        """Open folder dialog"""
        folder_path = filedialog.askdirectory(title="Select Output Folder")
        if folder_path:
            self.output_folder.set(folder_path)
            self.log_message(f"Output: {Path(folder_path).name}", "info")
    
    def start_extraction(self):
        """Start extraction"""
        if not self.usdz_file_path.get():
            messagebox.showerror("Error", "Select a USDZ file first")
            return
        
        if not os.path.exists(self.usdz_file_path.get()):
            messagebox.showerror("Error", "File not found")
            return
        
        self.is_processing = True
        self.extract_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Processing...")
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
        
        thread = Thread(target=self.extraction_worker)
        thread.daemon = True
        thread.start()
    
    def extraction_worker(self):
        """Worker thread"""
        try:
            mode = self.analysis_mode.get()
            
            if mode == "advanced":
                self.advanced_extraction()
            else:
                self.basic_extraction()
            
            self.queue.put(("log", "=" * 70, "header"))
            self.queue.put(("log", "Extraction Complete!", "success"))
            self.queue.put(("status", "Complete"))
        
        except Exception as e:
            self.queue.put(("log", f"ERROR: {str(e)}", "error"))
            self.queue.put(("status", "Error"))
    
    def advanced_extraction(self):
        """Advanced building analysis"""
        self.queue.put(("log", "=" * 70, "header"))
        self.queue.put(("log", "ADVANCED BUILDING ANALYSIS", "header"))
        self.queue.put(("log", "=" * 70, "header"))
        
        usdz_file = self.usdz_file_path.get()
        output_folder = self.output_folder.get()
        output_csv = os.path.join(output_folder, f"{Path(usdz_file).stem}_analysis.csv")
        
        self.queue.put(("log", f"\nProcessing: {Path(usdz_file).name}\n", "info"))
        
        # Extract
        analyzer = self._analyze_building(usdz_file)
        
        # Export
        self._export_advanced(analyzer, output_csv)
    
    def basic_extraction(self):
        """Basic extraction"""
        self.queue.put(("log", "=" * 70, "header"))
        self.queue.put(("log", "BASIC EXTRACTION", "header"))
        self.queue.put(("log", "=" * 70, "header"))
        
        usdz_file = self.usdz_file_path.get()
        output_folder = self.output_folder.get()
        output_csv = os.path.join(output_folder, f"{Path(usdz_file).stem}_data.csv")
        
        self.queue.put(("log", f"\nProcessing: {Path(usdz_file).name}\n", "info"))
        
        # Extract
        data = self._extract_basic(usdz_file)
        
        # Export
        self._export_basic(data, output_csv)
    
    def _analyze_building(self, usdz_file):
        """Build analysis"""
        stage = Usd.Stage.Open(usdz_file)
        if not stage:
            raise Exception("Cannot open file")
        
        walls, windows, doors, floors = [], [], [], []
        
        self._traverse_advanced(stage.GetPseudoRoot(), walls, windows, doors, floors)
        
        self.queue.put(("log", f"\nFound: {len(walls)} walls, {len(windows)} windows, {len(doors)} doors\n", "info"))
        
        # Cluster walls
        clusters = self._cluster_walls(walls)
        
        for building_name, wall_group in clusters.items():
            self.queue.put(("log", f"{building_name}:", "header"))
            for wall in wall_group:
                wall_type = self._determine_wall_type(wall, wall_group)
                self.queue.put(("log", f"  - {Path(wall['name']).name}: {wall_type} ({wall['width']:.2f}m)", "info"))
        
        return {
            'walls': walls,
            'windows': windows,
            'doors': doors,
            'floors': floors,
            'clusters': clusters
        }
    
    def _extract_basic(self, usdz_file):
        """Basic extraction"""
        stage = Usd.Stage.Open(usdz_file)
        if not stage:
            raise Exception("Cannot open file")
        
        walls, windows, doors, floors = [], [], [], []
        
        self._traverse_basic(stage.GetPseudoRoot(), walls, windows, doors, floors)
        
        self.queue.put(("log", f"\nSummary:", "header"))
        self.queue.put(("log", f"  Walls: {len(walls)}", "info"))
        self.queue.put(("log", f"  Windows: {len(windows)}", "info"))
        self.queue.put(("log", f"  Doors: {len(doors)}", "info\n"))
        
        return {
            'walls': walls,
            'windows': windows,
            'doors': doors,
            'floors': floors
        }
    
    def _traverse_advanced(self, prim, walls, windows, doors, floors):
        """Traverse for advanced analysis"""
        try:
            prim_path = str(prim.GetPath()).lower()
            bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
            bounds = bbox_cache.ComputeWorldBound(prim)
            range_obj = bounds.GetRange()
            
            if not range_obj.IsEmpty():
                min_pt = range_obj.GetMin()
                max_pt = range_obj.GetMax()
                
                elem = {
                    'name': str(prim.GetPath()),
                    'width': abs(max_pt[0] - min_pt[0]),
                    'height': abs(max_pt[2] - min_pt[2]),
                    'depth': abs(max_pt[1] - min_pt[1]),
                    'pos_x': min_pt[0],
                    'pos_y': min_pt[1],
                    'pos_z': min_pt[2]
                }
                
                if 'wall' in prim_path:
                    walls.append(elem)
                elif 'window' in prim_path:
                    windows.append(elem)
                elif 'door' in prim_path:
                    doors.append(elem)
                elif 'floor' in prim_path:
                    floors.append(elem)
        except:
            pass
        
        for child in prim.GetChildren():
            self._traverse_advanced(child, walls, windows, doors, floors)
    
    def _traverse_basic(self, prim, walls, windows, doors, floors):
        """Traverse for basic extraction"""
        try:
            prim_path = str(prim.GetPath()).lower()
            bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
            bounds = bbox_cache.ComputeWorldBound(prim)
            range_obj = bounds.GetRange()
            
            if not range_obj.IsEmpty():
                min_pt = range_obj.GetMin()
                max_pt = range_obj.GetMax()
                
                elem = {
                    'name': str(prim.GetPath()),
                    'width': abs(max_pt[0] - min_pt[0]),
                    'height': abs(max_pt[2] - min_pt[2]),
                    'depth': abs(max_pt[1] - min_pt[1]),
                    'pos_x': min_pt[0],
                    'pos_y': min_pt[1],
                    'pos_z': min_pt[2]
                }
                
                if 'wall' in prim_path:
                    walls.append(elem)
                elif 'window' in prim_path:
                    windows.append(elem)
                elif 'door' in prim_path:
                    doors.append(elem)
                elif 'floor' in prim_path:
                    floors.append(elem)
        except:
            pass
        
        for child in prim.GetChildren():
            self._traverse_basic(child, walls, windows, doors, floors)
    
    def _cluster_walls(self, walls):
        """Cluster walls into buildings"""
        clusters = defaultdict(list)
        used = set()
        
        for wall in walls:
            if id(wall) in used:
                continue
            
            current_cluster = [wall]
            used.add(id(wall))
            
            for other_wall in walls:
                if id(other_wall) in used:
                    continue
                if abs(wall['pos_y'] - other_wall['pos_y']) < 1.0:
                    current_cluster.append(other_wall)
                    used.add(id(other_wall))
            
            building_name = "Main" if len(clusters) == 0 else f"Extension_{len(clusters)}"
            clusters[building_name] = current_cluster
        
        return clusters
    
    def _determine_wall_type(self, wall, building_walls):
        """Determine wall type"""
        x_coords = [w['pos_x'] for w in building_walls]
        y_coords = [w['pos_y'] for w in building_walls]
        
        min_x, max_x = min(x_coords), max(x_coords)
        min_y, max_y = min(y_coords), max(y_coords)
        
        tolerance = 0.5
        is_perimeter = (
            abs(wall['pos_x'] - min_x) < tolerance or
            abs(wall['pos_x'] - max_x) < tolerance or
            abs(wall['pos_y'] - min_y) < tolerance or
            abs(wall['pos_y'] - max_y) < tolerance
        )
        
        return 'external' if is_perimeter else 'party'
    
    def _export_advanced(self, analyzer, output_file):
        """Export advanced analysis"""
        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            
            writer.writerow(['ADVANCED BUILDING ANALYSIS'])
            writer.writerow([])
            writer.writerow(['Building Part', 'Type', 'Item', 'Width (m)', 'Height (m)', 'Area (m²)'])
            
            clusters = analyzer['clusters']
            for building_name, walls_in_group in clusters.items():
                for wall in walls_in_group:
                    wall_type = self._determine_wall_type(wall, walls_in_group)
                    area = wall['width'] * wall['height']
                    writer.writerow([
                        building_name,
                        wall_type,
                        Path(wall['name']).name,
                        round(wall['width'], 3),
                        round(wall['height'], 3),
                        round(area, 3)
                    ])
            
            writer.writerow([])
            writer.writerow(['WINDOWS'])
            writer.writerow([])
            writer.writerow(['Window', 'Width (m)', 'Height (m)', 'Area (m²)'])
            for window in analyzer['windows']:
                area = window['width'] * window['height']
                writer.writerow([
                    Path(window['name']).name,
                    round(window['width'], 3),
                    round(window['height'], 3),
                    round(area, 3)
                ])
        
        self.queue.put(("log", f"\nExported to: {Path(output_file).name}", "success"))
    
    def _export_basic(self, data, output_file):
        """Export basic data"""
        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            
            writer.writerow(['Data Type', 'Name', 'Width (m)', 'Height (m)', 'Depth (m)', 'Area (m²)'])
            
            for wall in data['walls']:
                area = wall['width'] * wall['height']
                writer.writerow(['Wall', Path(wall['name']).name, round(wall['width'], 3),
                               round(wall['height'], 3), round(wall['depth'], 3), round(area, 3)])
            
            for window in data['windows']:
                area = window['width'] * window['height']
                writer.writerow(['Window', Path(window['name']).name, round(window['width'], 3),
                               round(window['height'], 3), round(window['depth'], 3), round(area, 3)])
            
            for door in data['doors']:
                area = door['width'] * door['height']
                writer.writerow(['Door', Path(door['name']).name, round(door['width'], 3),
                               round(door['height'], 3), round(door['depth'], 3), round(area, 3)])
        
        self.queue.put(("log", f"\nExported to: {Path(output_file).name}", "success"))
    
    def clear_log(self):
        """Clear log"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    def open_output_folder(self):
        """Open output folder"""
        folder = self.output_folder.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showerror("Error", "Output folder not found")
    
    def check_queue(self):
        """Check queue"""
        try:
            while True:
                msg_type, content, *extra = self.queue.get_nowait()
                
                if msg_type == "log":
                    tag = extra[0] if extra else "info"
                    self.log_message(content, tag)
                
                elif msg_type == "status":
                    self.status_label.config(text=content)
                    if content == "Complete":
                        self.progress.stop()
                        self.extract_button.config(state='normal')
                        self.is_processing = False
                        messagebox.showinfo("Success", "Extraction complete!")
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)


def main():
    """Main"""
    root = tk.Tk()
    app = MasterUSDAExtractor(root)
    root.mainloop()


if __name__ == "__main__":
    main()

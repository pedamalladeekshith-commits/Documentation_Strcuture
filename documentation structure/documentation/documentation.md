---
marp: true
---
# GHBMC File Processor

## User Training Manual
*A Complete Guide to Processing Your Simulation Data*

---

## Agenda

- What is the GHBMC File Processor?
- Main Interface Overview
- **Part 1:** Generation Tab (3 Steps)
- **Part 2:** CSV Merge & Append
- **Part 3:** Troubleshooting
- Quick Start Workflow
- Q&A

---

## Your Personal Simulation Data Assistant

The GHBMC File Processor is designed to save you hours of manual work by automating your simulation data analysis:

- ✅ **Creates batch scripts** to analyze your simulation data
- ✅ **Runs scripts automatically** across multiple folders
- ✅ **Monitors progress** of your analysis in real-time
- ✅ **Combines results** from different folders into master files

### Bottom Line: Saves you hours of manual work!


## Main Interface Overview

The application has three main tabs:

1. **Generation** - Create and run your analysis
2. **CSV Merge & Append** - Combine data from multiple files
3. **Help & Document** - Find guides and documentation

![Main Application Window Screenshot](tabs.png)

---

## Tab Navigation and Workflow

The application is divided into key sections (tabs).  
Each tab focuses on a different stage of your workflow:

Generation Tab
├── Batch Generator → Create scripts for analysis
├── Execute Analysis → Run and monitor batch scripts
└── Dashboard → Track real-time status of all processes

CSV Merge & Append Tab
└── Merge or append CSV files into master datasets

Help & Document Tab
└── Access guides, documentation, and troubleshooting info

---
#  Generation Tab
## Follow These Steps in Order:
### Step 1: Batch Generator
Set up your analysis parameters • Select folders to process • Generate batch scripts
⬇️
### Step 2: Execute Analysis
Run the scripts you created • Monitor execution progress • Organize output files
⬇️
### Step 3: Dashboard
View real-time status updates • Monitor all processing steps • Check results and files

---
![Main Application Window Screenshot](genration_tab.png)

## Step 1 - Batch Generator Interface

![Batch Generator Interface Screenshot](Batch_generator.png)

### Key Areas:
1. **Top:** Select your main project folder
2. **Middle:** Choose which subfolders to process
3. **Bottom Left:** Configure occupant model settings
4. **Bottom Middle:** Check file availability
5. **Bottom Right:** Choose analysis options

---

## Understanding the File Validation Output

*[Image placeholder: File Validation Output Screenshot]*

### Status Indicators:
- **🔴 Red Text = Problem!**
  - "Numbering file is missing"
  - Must fix before continuing

- **🟢 Green Text = Good to Go!**
  - "Available: 25YO, 45YO, 65YO"
  - All required files found

---

## Configuration Options

### Occupant Settings:
- **Occupant:** Select model type (F50-O, etc.)
- **Version:** Choose version number
- **Base Folder:** Location of occupant files

### Analysis Options:
- **Body Regions:** ☑ Chest, ☑ Lumbar, etc.
- **Age Groups:** ☑ 25 Years, ☑ 45 Years, ☑ 65 Years
- **Additional Options:**
  - ☑ Generate Full Report
  - ☑ Generate All CSV Files

---

## How to Use Batch Generator

### Follow These Steps:
1. Click **Browse Folder** → Select main project folder
2. Wait for subfolder list → Check boxes for folders to process
3. Select **Occupant** and **Version** from dropdowns
4. Verify all files are available (🟢 green text)
5. Choose **Body Regions** and **Age Groups**
6. Select **Additional Options** if needed
7. Click **Generate Batch Files**

### Result: Batch Files Generator!

---

### Step 1 - Batch Generator Interface

<div style="display: flex; align-items: flex-start; gap: 30px;">

<div style="flex: 1;">
<img src="batch_generator.png" alt="Batch Generator" style="width:100%; height:auto;"/>
</div>

<div style="flex: 1; font-size: 20px;">
<h3>Batch Generator Tab</h3>
<p>
This is where you:
<ul>
<li>Select project folders</li>
<li>Configure occupant models</li>
<li>Validate required files</li>
<li>Choose analysis options</li>
<li>Generate batch scripts</li>
</ul>
</p>
</div>

</div>

---

## Step 2 - Execute Analysis

![Execute Analysis Interface Screenshot](Execute analysis.png)

### What This Does:
- ✅ Runs your batch scripts
- ✅ Validates analysis completed successfully
- ✅ Organizes output files neatly
- ✅ Performs final quality checks

---

## Processing Options

### Recommended Settings:
- ☑ **Execute Batch File** - Runs your analysis scripts
- ☑ **Enable Validation** - Checks if analysis worked properly
- ☑ **Enable Sorting** - Organizes output files into folders
- ☑ **Enable Verification** - Final quality check

### Pro Tip: Enable all options for best results!

---

## How to Execute Analysis

### Simple Process:
1. Click **Select Main Folder** (same as Step 1)
2. Review list of folders with batch scripts
3. Check all processing options (recommended)
4. Select folders to process
5. Click **Execute Selected**
6. Watch the **Execution Log** for progress

### Sit back and let the application work!

---

## Step 3 - Your Mission Control Center (Dashboard)

![Dashboard Interface Screenshot](Dashboard.png)

---

### Color-Coded Status Grid:
- 🟢 **Green** = Completed successfully
- 🟡 **Yellow** = Currently running
- 🔴 **Red** = Failed or error
- ⚪ **Gray** = Not started/skipped

### Features:
- Real-time status updates
- Click any folder for detailed information
- Progress tracking across all processes
- Quick identification of issues
---

# Folder Naming Rule 

## Required Structure

Each project folder must follow this naming style:
001_ProjectA
└── run_analysis.bat
002_ProjectB
└── run_analysis.bat
003_TestCase
└── run_analysis.bat

---
## Guidelines

-  **Numeric Prefix**: Each folder starts with a 3-digit number (001, 002, 003…).
-  **Folder Name**: Original folder name follows the number.
-  **Batch File**: Every folder **must contain** a `run_analysis.bat`.




## Why This Is Important?

- ✅ Keeps folders in correct order  
- ✅ Ensures analysis runs consistently  
- ✅ Easy to track and merge results
---

## Path Resolver 

The GHBMC File Processor uses a **Path Resolver** to handle flexible folder structures.  
This helps when folder names may change (like including age or occupant type).

### How It Works:
- Looks for special placeholders in paths:  
  **`<foldernameSW{pattern}>`**
- Replaces the placeholder with matching folder names
- Finds all folders that begin with the given **pattern**

---

## Example of Path Resolver
### Purpose:
Combine results from multiple analysis runs into master files

### Two Main Functions:

#### CSV Merge:
- Combines files with same structure
- Adds source folder information
- Creates consolidated datasets

#### CSV Append:
- Adds new data to existing files
- Maintains data integrity

---
- Updates master files

![CSV Merge Interface Screenshot](csv_merger.png)


## How to Use CSV Merge & Append

### For CSV Merge:
1. Select **Input Folder** containing CSV files
2. Choose **Output Folder** for merged results
3. Click **Merge CSV Files**
4. Review merge log for results

### For CSV Append:
1. Select **Source File** (new data)
2. Select **Target File** (existing data)
3. Choose **Output Location**
4. Click **Append CSV Files**

---

## Step-by-Step Guide to Appending CSV Files

### Follow these steps to append data to your CSV files:

1.  **Select Source and Target Files:** Choose the source file with the new data and the target file where you want to add it.
2.  **Choose Output Location:** Select the folder where the appended file will be saved.
3.  **Click Append:** Click the "Append CSV Files" button to start the process.

![Check box selection](append.png)

---

## Troubleshooting Guide

### Common Problems & Solutions:

**Problem:** 🔴 "Numbering file is missing"  
**Solution:** Check Occupant/Version selection and Base Folder path

**Problem:** No subfolders appear  
**Solution:** Verify correct parent folder and check permissions

**Problem:** Batch execution fails  
**Solution:** Check Execution Log for errors, verify input files exist

**Problem:** 🔴 Red status in Dashboard  
**Solution:** Click folder for details, check logs, try re-running

**Problem:** CSV merge creates empty files  
**Solution:** Verify input files have data and correct format

---

## Error Messages Explained

### Generation Tab Errors:
- **"Path not found"** → Check folder exists and is accessible
- **"Invalid occupant selection"** → Verify occupant files in base folder
- **"No subfolders detected"** → Ensure parent folder contains analysis folders

### Execution Errors:
- **"Batch file not found"** → Run Batch Generator first
- **"Analysis failed"** → Check input files and system resources
- **"Validation error"** → Review output files for completeness

### CSV Processing Errors:
- **"File format mismatch"** → Ensure all CSV files have compatible structure
- **"Permission denied"** → Check file/folder permissions and close Excel files

---

## Best Practices

### Before Starting:
- Organize your project folders clearly
- Ensure all required input files are present
- Close Excel or other applications using CSV files
- Have sufficient disk space for outputs

### During Processing:
- Monitor the Dashboard for real-time status
- Don't move or rename folders during execution
- Check logs regularly for any warnings
- Allow processes to complete fully

### After Completion:
- Verify all outputs are generated correctly
- Back up important results
- Use CSV Merge for consolidated reporting
- Clean up temporary files if needed

---

## Quick Start Workflow

### Your First Time Using the Application

#### 5 Minutes Setup:
1. **Generation → Batch Generator** - Configure and generate scripts
2. **Generation → Execute Analysis** - Run everything with all options enabled
3. **Generation → Dashboard** - Monitor until all green
4. **CSV Merge & Append** - Optional: combine results
5. **Celebrate!** 🎉 Your analysis is complete

---

## Advanced Features

### Batch Processing Tips:
- Process similar analyses together
- Use consistent folder naming
- Group by occupant type or test conditions

### Dashboard Shortcuts:
- Right-click folders for context menus
- Use filters to show only specific statuses
- Export status reports for documentation

### CSV Processing Tips:
- Merge similar file types together
- Use descriptive output file names
- Keep original files as backup

---

# Folder & File Naming Rules 🗂️

## Required Naming Structure

All selected folders **must** follow this strict format:

foldername_subfoldername_Numbering.hbm
foldername_subfoldername_(XX)YO.calc
foldername_subfoldername

---
## Rules to Follow ✅

- 📂 **Folder Naming:**  
  Use `foldername_subfoldername`

- 📄 **HBM File:**  
  Must be named `foldername_subfoldername_Numbering.hbm`

- 📄 **CALC File:**  
  Must be named `foldername_subfoldername_(XX)YO.calc`  
  *(e.g., `GHBMC_v6p0p1_25YO.calc`)*


---
## Error Handling 🚫

- If **any file/folder does not follow the naming rule**:  
  -  The system will show an **error**  
  - File will **not be accepted** as input  

### Correct naming is mandatory for successful processing!

---

## Keyboard Shortcuts

### Navigation:
- **Ctrl + Tab** - Switch between tabs
- **F5** - Refresh current view
- **Ctrl + R** - Reload dashboard status

### Processing:
- **Ctrl + G** - Go to Batch Generator
- **Ctrl + E** - Go to Execute Analysis  
- **Ctrl + D** - Go to Dashboard

---

## Getting Help

### Built-in Help:
- **Help & Document** tab contains detailed guides
- Tooltips available on most interface elements
- Error messages include suggested solutions

### Additional Resources:
- User manual (this document)
- Video tutorials (if available)
- Support contact information

---

## GHBMC File Processor Training Complete

### You now know how to:
- ✅ Set up and generate batch scripts
- ✅ Execute analysis across multiple folders
- ✅ Monitor progress and troubleshoot issues
- ✅ Combine results into master files
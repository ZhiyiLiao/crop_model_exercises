# Crop Model Modules (Exercises and Modular Implementations)

This repository contains a collection of research-oriented exercises and modular implementations related to process-based crop growth modeling.

The purpose of this repository is to:
- understand the internal structure of crop growth models,
- practice model calibration and data assimilation using WOFOST/PCSE,
- implement and test key sub-modules such as phenology, soil water balance, and nitrogen balance.

These codes are developed as part of my self-directed training in crop modeling and are not intended as a complete operational model.


## Repository Structure

### 1. Phenology
Standalone implementations of crop phenology modules based on thermal time and development stage concepts.

### 2. Soil
Soil-related modules, including soil physical properties and parameter handling.

### 3. Soil Water Balance
Implementation and testing of soil water balance processes.

### 4. Soil Nitrogen Balance
Simplified soil nitrogen balance and nitrogen availability simulations.

### 5. Weather
Weather data preprocessing and format transformation for model inputs.

### 6. Yield
Yield estimation components, including:
- LAI simulation,
- biomass accumulation,
- dry matter partitioning, 
- respiration processes.

### 7. WOFOST_PCSE
Exercises using the PCSE framework to:
- calibrate WOFOST parameters,
- replace and preprocess weather inputs,
- explore basic data assimilation approaches.

## Research Context

This repository reflects my background in crop growth modeling, where I combine:
- process-based modeling,
- parameter calibration,
- meteorological and remote sensing data processing.

Some components are inspired by existing models such as WOFOST and DSSAT, while the implementations are written independently for learning and research purposes.

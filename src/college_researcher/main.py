#!/usr/bin/env python

import sys
import os
import warnings
from datetime import datetime
from college_researcher.crew import CollegeResearchCrew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

def run():
    """Run the college research crew."""
    inputs = {
        'state': 'GA',
        'field_of_study': 'Architecture',
        'level': "Bachelor's",
    }

    # Create and run the crew
    result = CollegeResearchCrew().crew().kickoff(inputs=inputs)

    # Print the result
    print("\n\n=== FINAL REPORT ===\n\n")
    print(result.raw)
    print("\n\nReport has been saved to output/report.md")

if __name__ == "__main__":
    run()
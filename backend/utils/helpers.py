SAMPLE_RUBRICS = {
    "Written Essay / Technical Report": [
        {
            "criterion_name": "Thesis & Argument Clarity",
            "description": "Clear central thesis, logical structure, and coherent argumentative progression.",
            "max_marks": 25.0
        },
        {
            "criterion_name": "Evidence & Analysis",
            "description": "Relevant supporting examples, thorough analysis, and depth of subject knowledge.",
            "max_marks": 30.0
        },
        {
            "criterion_name": "Organization & Structure",
            "description": "Smooth transitions, clear paragraph focus, and strong introductory and concluding sections.",
            "max_marks": 25.0
        },
        {
            "criterion_name": "Grammar, Mechanics & Academic Style",
            "description": "Grammatical precision, academic vocabulary, concise phrasing, and correct formatting.",
            "max_marks": 20.0
        }
    ],
    "Python Coding Assignment": [
        {
            "criterion_name": "Functional Correctness & Logic",
            "description": "Code correctly solves the assigned problem, handles edge cases, and produces accurate outputs.",
            "max_marks": 35.0
        },
        {
            "criterion_name": "Code Structure & Modularity",
            "description": "Appropriate use of functions/classes, proper decomposition, and absence of redundant code.",
            "max_marks": 25.0
        },
        {
            "criterion_name": "Readability & Documentation",
            "description": "Meaningful variable/function names, informative docstrings, and clean Pythonic formatting (PEP 8).",
            "max_marks": 20.0
        },
        {
            "criterion_name": "Error Handling & Efficiency",
            "description": "Graceful handling of potential runtime errors/invalid inputs and reasonable algorithmic complexity.",
            "max_marks": 20.0
        }
    ],
    "Short Answer / Conceptual Exam": [
        {
            "criterion_name": "Core Concept Accuracy",
            "description": "Accurately defines and explains the fundamental concepts required by the prompt.",
            "max_marks": 40.0
        },
        {
            "criterion_name": "Applied Examples",
            "description": "Provides valid real-world or theoretical examples illustrating the concepts.",
            "max_marks": 30.0
        },
        {
            "criterion_name": "Clarity & Conciseness",
            "description": "Clear and focused explanation without extraneous or inaccurate filler.",
            "max_marks": 30.0
        }
    ]
}

SAMPLE_SUBMISSIONS = {
    "written": {
        "title": "Ethical Considerations in Autonomous Vehicle Decision-Making",
        "instructions": "Discuss the ethical dilemmas faced by autonomous vehicles when making split-second collision decisions. Analyze how utilitarian vs deontological frameworks apply.",
        "content": (
            "Autonomous vehicles (AVs) represent one of the most promising technological leaps of our era, "
            "yet their deployment introduces profound ethical dilemmas. Central to this discourse is the algorithmic "
            "trolley problem: when an unavoidable collision occurs, how should the vehicle's decision-making system choose "
            "between harming its passengers or pedestrians?\n\n"
            "From a utilitarian perspective, the algorithm must prioritize minimizing total aggregate harm. If swerving into "
            "a concrete barrier guarantees the death of the single passenger but spares a group of five schoolchildren crossing "
            "the street, utilitarian calculus demands the sacrifice of the passenger. However, as philosophers argue, "
            "pure consequentialism encounters severe moral intuition resistance when innocent individuals are instrumentalized.\n\n"
            "In contrast, deontological ethics, grounded in Kantian imperatives, posits that individuals possess inherent dignity "
            "and cannot be treated merely as a means to an end. Under this doctrine, programming a car to intentionally crash into "
            "its owner violates duty, regardless of pedestrian count. A major weakness in contemporary AV governance is the absence "
            "of universal consensus on which moral framework manufacturers should encode.\n\n"
            "In conclusion, AV manufacturers and policymakers cannot rely exclusively on utilitarian optimization. Transparent, "
            "democratically vetted guidelines combined with stringent collision-avoidance speed thresholds offer a pragmatic path forward."
        )
    },
    "python": {
        "title": "Optimized Fibonacci and Sequence Analysis",
        "instructions": "Implement an efficient Fibonacci generator with memoization, input validation, and an analysis function that computes statistics on the generated sequence.",
        "content": '''"""
Module: fibonacci_analysis.py
Description: Computes Fibonacci sequences efficiently using memoization and analyzes sequence metrics.
"""

from typing import List, Dict

class FibonacciAnalyzer:
    """Computes and analyzes Fibonacci numbers with caching for optimal performance."""
    
    def __init__(self):
        self._memo: Dict[int, int] = {0: 0, 1: 1}

    def get_fibonacci(self, n: int) -> int:
        """
        Computes the nth Fibonacci number recursively with memoization.
        Raises ValueError for negative inputs.
        """
        if not isinstance(n, int):
            raise TypeError(f"Expected integer input, got {type(n).__name__}")
        if n < 0:
            raise ValueError(f"Input must be non-negative integer, got {n}")
            
        if n in self._memo:
            return self._memo[n]
            
        self._memo[n] = self.get_fibonacci(n - 1) + self.get_fibonacci(n - 2)
        return self._memo[n]

    def generate_sequence(self, count: int) -> List[int]:
        """Generates a list containing the first `count` Fibonacci numbers."""
        if count <= 0:
            return []
        return [self.get_fibonacci(i) for i in range(count)]

    def compute_statistics(self, sequence: List[int]) -> Dict[str, float]:
        """Calculates basic summary statistics for the sequence."""
        if not sequence:
            return {"count": 0, "mean": 0.0, "max": 0, "even_count": 0}
            
        total = sum(sequence)
        mean_val = total / len(sequence)
        even_numbers = [x for x in sequence if x % 2 == 0]
        
        return {
            "count": len(sequence),
            "sum": total,
            "mean": round(mean_val, 2),
            "max": max(sequence),
            "even_count": len(even_numbers)
        }
'''
    }
}

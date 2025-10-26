let isExerciseActive = false; // Flag to check if any exercise is active

// Show content after 3 seconds of video
window.onload = function() {
    const introVideo = document.getElementById('intro-video');
    const introVideoContainer = document.getElementById('intro-video-container');
    
    // Wait for 3 seconds and hide the video
    setTimeout(() => {
        introVideoContainer.style.display = 'none'; // Hide video container
        document.body.classList.add('show-content'); // Show the main content
    }, 3000); // 3 seconds
};

function startExercise(exerciseType) {
    if (isExerciseActive) return; // Do nothing if an exercise is already active
    
    isExerciseActive = true; // Set the flag to true to indicate that an exercise is running

    // Disable all buttons
    const allButtons = document.querySelectorAll('.action-btn');
    allButtons.forEach(button => button.disabled = true);

    let inhaleTime, holdTime, exhaleTime;

    // Define the timings based on the exercise type
    if (exerciseType === 'deep') {
        inhaleTime = 4;
        holdTime = 4;
        exhaleTime = 6;
    } else if (exerciseType === 'box') {
        inhaleTime = 4;
        holdTime = 4;
        exhaleTime = 4;
    } else if (exerciseType === 'fourSevenEight') {
        inhaleTime = 4;
        holdTime = 7;
        exhaleTime = 8;
    }

    // Get the elements related to the exercise type
    const inhaleElement = document.getElementById(exerciseType + '-inhale');
    const holdElement = document.getElementById(exerciseType + '-hold');
    const exhaleElement = document.getElementById(exerciseType + '-exhale');
    const animationContainer = document.getElementById(exerciseType + '-animation');
    const exerciseSection = document.getElementById(exerciseType + '-breathing');

    // Show the animation container
    animationContainer.style.display = 'block';

    // Function to animate each action (Inhale, Hold, Exhale)
    function animateAction(element, time, color) {
        element.style.opacity = 1;
        element.style.color = color;
        setTimeout(() => {
            element.style.opacity = 0;
        }, time * 1000);
    }

    // Start animating each phase in sequence
    animateAction(inhaleElement, inhaleTime, 'green'); // Inhale in green
    setTimeout(() => animateAction(holdElement, holdTime, 'orange'), inhaleTime * 1000); // Hold in orange
    setTimeout(() => animateAction(exhaleElement, exhaleTime, 'red'), (inhaleTime + holdTime) * 1000); // Exhale in red

    // Hide the animation container after the exercise completes and re-enable the buttons
    setTimeout(() => {
        animationContainer.style.display = 'none';
        exerciseSection.style.transform = 'scale(1)';
        isExerciseActive = false; // Set the flag to false
        allButtons.forEach(button => button.disabled = false); // Re-enable all buttons
    }, (inhaleTime + holdTime + exhaleTime) * 1000);
}

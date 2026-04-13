// Main JavaScript for Career Prediction System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Handle form validation
    const form = document.getElementById('careerForm');
    if (form) {
        form.addEventListener('submit', function(e) {
            // Validate all required fields
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                alert('Please fill all required fields.');
            }
        });
    }
    
    // Range slider updates
    const rangeSliders = document.querySelectorAll('input[type="range"]');
    rangeSliders.forEach(slider => {
        const outputId = slider.id.replace('_range', '');
        const outputField = document.getElementById(outputId);
        
        if (outputField) {
            // Update output field when slider changes
            slider.addEventListener('input', function() {
                outputField.value = this.value;
                
                // Update color based on value
                updateSliderColor(this, outputField);
            });
            
            // Initialize color
            updateSliderColor(slider, outputField);
        }
    });
    
    // Number input updates for range sliders
    const numberInputs = document.querySelectorAll('input[type="number"][readonly]');
    numberInputs.forEach(input => {
        const rangeId = input.id + '_range';
        const rangeSlider = document.getElementById(rangeId);
        
        if (rangeSlider) {
            input.addEventListener('change', function() {
                const value = Math.min(Math.max(this.value, rangeSlider.min), rangeSlider.max);
                rangeSlider.value = value;
                updateSliderColor(rangeSlider, this);
            });
        }
    });
    
    // Function to update slider color based on value
    function updateSliderColor(slider, outputField) {
        const value = parseInt(slider.value);
        const max = parseInt(slider.max);
        const percentage = (value / max) * 100;
        
        // Create gradient based on value
        let color;
        if (percentage < 30) {
            color = '#dc3545'; // Red for low
        } else if (percentage < 70) {
            color = '#ffc107'; // Yellow for medium
        } else {
            color = '#28a745'; // Green for high
        }
        
        slider.style.background = `linear-gradient(to right, ${color} 0%, ${color} ${percentage}%, #dee2e6 ${percentage}%, #dee2e6 100%)`;
        
        // Update output field color
        outputField.style.color = color;
        outputField.style.fontWeight = 'bold';
    }
    
    // Auto-calculate GPA if all subject scores are entered
    const subjectFields = ['math_score', 'science_score', 'english_score', 'computer_score', 'social_score'];
    subjectFields.forEach(fieldId => {
        const field = document.getElementById(fieldId);
        if (field) {
            field.addEventListener('change', calculateGPA);
        }
    });
    
    function calculateGPA() {
        let total = 0;
        let count = 0;
        
        subjectFields.forEach(fieldId => {
            const field = document.getElementById(fieldId);
            if (field && field.value) {
                total += parseFloat(field.value);
                count++;
            }
        });
        
        if (count === subjectFields.length) {
            const gpa = (total / count) / 10; // Convert to 0-10 scale
            const gpaField = document.getElementById('gpa');
            if (gpaField) {
                gpaField.value = gpa.toFixed(2);
            }
        }
    }
    
    // Initialize charts on dashboard
    if (document.getElementById('probabilityChart')) {
        // Chart initialization is handled in the HTML
        console.log('Charts initialized');
    }
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
    
    // Add animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate__animated', 'animate__fadeInUp');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe all cards
    document.querySelectorAll('.card').forEach(card => {
        observer.observe(card);
    });
});

// API Functions
async function checkSystemStatus() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        console.log('System Status:', data);
        return data;
    } catch (error) {
        console.error('Error checking system status:', error);
        return null;
    }
}

async function getCareerList() {
    try {
        const response = await fetch('/api/careers');
        const data = await response.json();
        return data.careers;
    } catch (error) {
        console.error('Error getting career list:', error);
        return [];
    }
}

// Utility function to format percentage
function formatPercent(value) {
    return (value * 100).toFixed(1) + '%';
}

// Utility function to get career icon
function getCareerIcon(career) {
    const icons = {
        'IT': 'fa-laptop-code',
        'Engineering': 'fa-cogs',
        'Management': 'fa-user-tie',
        'Finance': 'fa-chart-line',
        'Creative Arts': 'fa-palette',
        'Healthcare': 'fa-heart-pulse',
        'Government Services': 'fa-landmark',
        'Research': 'fa-microscope'
    };
    return icons[career] || 'fa-briefcase';
}

// Load system status on dashboard
if (window.location.pathname === '/dashboard') {
    window.addEventListener('load', async function() {
        const status = await checkSystemStatus();
        if (status) {
            // Update dashboard with real stats if available
            console.log('System loaded successfully');
        }
    });
}

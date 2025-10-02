# 🎨 ClaimSafer Design System & Animation Guide

## 🎨 **Color Palette**

### Primary Brand Colors
```css
:root {
  /* Primary Brand Colors */
  --primary-navy: #213B4E;
  --primary-purple: #5F66D3;
  --primary-light: #8B9DC3;
  
  /* Neutral Grays */
  --gray-50: #F9FAFB;
  --gray-100: #F3F4F6;
  --gray-200: #E5E7EB;
  --gray-300: #D1D5DB;
  --gray-400: #9CA3AF;
  --gray-500: #6B7280;
  --gray-600: #4B5563;
  --gray-700: #374151;
  --gray-800: #1F2937;
  --gray-900: #111827;
  
  /* Status Colors */
  --success: #10B981;
  --warning: #F59E0B;
  --error: #EF4444;
  --info: #3B82F6;
}
```

### TailwindCSS Configuration
```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        'primary-navy': '#213B4E',
        'primary-purple': '#5F66D3',
        'primary-light': '#8B9DC3',
      },
      fontFamily: {
        'inter': ['Inter', 'system-ui', 'sans-serif'],
      },
      animation: {
        'spin-slow': 'spin 3s linear infinite',
        'bounce-in': 'bounceIn 1.2s cubic-bezier(.22,1.61,.36,1)',
        'fade-in-up': 'fadeInUp 0.8s ease-out',
        'logo-spin': 'logoSpin 2.5s cubic-bezier(.22,1.61,.36,1)',
        'bg-flow': 'bgFlow 8s ease-in-out infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        bounceIn: {
          '0%': { transform: 'scale(0.3) rotate(-10deg)', opacity: '0' },
          '50%': { transform: 'scale(1.05) rotate(5deg)' },
          '70%': { transform: 'scale(0.9) rotate(-2deg)' },
          '100%': { transform: 'scale(1) rotate(0deg)', opacity: '1' },
        },
        fadeInUp: {
          '0%': { transform: 'translateY(30px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        logoSpin: {
          '0%': { transform: 'scale(1) rotate(0deg)' },
          '50%': { transform: 'scale(1.1) rotate(135deg)' },
          '100%': { transform: 'scale(1) rotate(270deg)' },
        },
        bgFlow: {
          '0%, 100%': { transform: 'translateX(0) translateY(0)' },
          '25%': { transform: 'translateX(-10px) translateY(-5px)' },
          '50%': { transform: 'translateX(5px) translateY(-10px)' },
          '75%': { transform: 'translateX(-5px) translateY(5px)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        },
      },
    },
  },
}
```

## 🔤 **Typography System**

### Font Stack
```css
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
```

### Typography Scale
```css
.text-4xl { font-size: 2.25rem; line-height: 2.5rem; font-weight: 800; }
.text-3xl { font-size: 1.875rem; line-height: 2.25rem; font-weight: 700; }
.text-2xl { font-size: 1.5rem; line-height: 2rem; font-weight: 600; }
.text-xl { font-size: 1.25rem; line-height: 1.75rem; font-weight: 600; }
.text-lg { font-size: 1.125rem; line-height: 1.75rem; font-weight: 500; }
.text-base { font-size: 1rem; line-height: 1.5rem; font-weight: 400; }
.text-sm { font-size: 0.875rem; line-height: 1.25rem; font-weight: 400; }
.text-xs { font-size: 0.75rem; line-height: 1rem; font-weight: 400; }
```

## 🧩 **Component Library**

### Buttons
```css
/* Primary Button */
.btn-primary {
  @apply bg-primary-purple hover:bg-primary-navy text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg hover:shadow-xl;
}

/* Secondary Button */
.btn-secondary {
  @apply bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 px-6 rounded-lg transition-all duration-200 border border-gray-300;
}

/* Tab Button */
.btn-tab {
  @apply px-4 py-2 text-sm font-medium text-gray-500 hover:text-primary-purple border-b-2 border-transparent hover:border-primary-purple transition-all duration-200;
}

.btn-tab.active {
  @apply text-primary-purple border-primary-purple;
}
```

### Cards
```css
/* Main Card */
.card-main {
  @apply bg-white rounded-xl shadow-lg border border-gray-200 p-6 transition-all duration-200 hover:shadow-xl hover:border-primary-light;
}

/* Credit Card Style */
.card-credit {
  @apply bg-gradient-to-br from-primary-purple to-primary-navy text-white rounded-xl p-6 shadow-xl transform hover:scale-105 transition-all duration-300;
}

/* Info Card */
.card-info {
  @apply bg-blue-50 border border-blue-200 rounded-lg p-4 transition-all duration-200 hover:bg-blue-100;
}
```

### Forms
```css
/* Input Field */
.input-field {
  @apply w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-purple focus:border-transparent transition-all duration-200 bg-white;
}

/* Select Field */
.select-field {
  @apply w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-purple focus:border-transparent transition-all duration-200 bg-white appearance-none;
}

/* Label */
.form-label {
  @apply block text-sm font-medium text-gray-700 mb-2;
}
```

## 🎭 **Animation System**

### Loading Screen Animations
```css
/* Animated Background */
.bg-animated {
  background: linear-gradient(135deg, #213B4E 0%, #5F66D3 50%, #8B9DC3 100%);
  animation: bgFlow 8s ease-in-out infinite;
}

/* Floating Particles */
.particle {
  @apply absolute w-2 h-2 bg-white rounded-full opacity-60;
  animation: float 6s ease-in-out infinite;
}

.particle:nth-child(1) { top: 20%; left: 10%; animation-delay: 0s; }
.particle:nth-child(2) { top: 60%; left: 20%; animation-delay: 1s; }
.particle:nth-child(3) { top: 40%; left: 80%; animation-delay: 2s; }
.particle:nth-child(4) { top: 80%; left: 70%; animation-delay: 3s; }
.particle:nth-child(5) { top: 30%; left: 50%; animation-delay: 4s; }
.particle:nth-child(6) { top: 70%; left: 30%; animation-delay: 5s; }
.particle:nth-child(7) { top: 10%; left: 60%; animation-delay: 6s; }
.particle:nth-child(8) { top: 50%; left: 90%; animation-delay: 7s; }
.particle:nth-child(9) { top: 90%; left: 40%; animation-delay: 8s; }

/* Logo Bounce Animation */
.logo-bounce {
  animation: bounceIn 1.2s cubic-bezier(.22,1.61,.36,1);
}

/* Progress Bar */
.progress-bar {
  @apply w-full bg-gray-200 rounded-full h-2 overflow-hidden;
}

.progress-fill {
  @apply h-full bg-gradient-to-r from-primary-purple to-primary-navy rounded-full transition-all duration-1000 ease-out;
  animation: progressFill 2s ease-out;
}

@keyframes progressFill {
  from { width: 0%; }
  to { width: 100%; }
}
```

### UI Interaction Animations
```css
/* Fade In Up (Universal Entrance) */
.fade-in-up {
  animation: fadeInUp 0.8s ease-out;
}

/* Main Content Transition */
.content-transition {
  @apply transition-all duration-300 ease-out;
}

/* Toast Notifications */
.toast {
  @apply fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transform transition-all duration-200;
  animation: slideInRight 0.3s ease-out;
}

@keyframes slideInRight {
  from { transform: translateX(100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}

/* Hover Effects */
.hover-lift {
  @apply transition-all duration-200 transform hover:scale-105 hover:shadow-lg;
}

.hover-glow {
  @apply transition-all duration-200 hover:shadow-lg hover:shadow-primary-purple/25;
}
```

### Logo Animations
```css
/* Logo Spin Animation */
.logo-spin {
  animation: logoSpin 2.5s cubic-bezier(.22,1.61,.36,1);
}

/* SVG Path Staggering */
.logo-path-1 { animation-delay: 0.3s; }
.logo-path-2 { animation-delay: 0.5s; }
.logo-path-3 { animation-delay: 0.7s; }
```

### Modal Animations
```css
/* Modal Backdrop */
.modal-backdrop {
  @apply fixed inset-0 bg-black bg-opacity-50 backdrop-blur-sm transition-all duration-300;
}

/* Modal Content */
.modal-content {
  @apply bg-white rounded-xl shadow-2xl transform transition-all duration-300;
  animation: modalSlideIn 0.3s ease-out;
}

@keyframes modalSlideIn {
  from { transform: scale(0.9) translateY(-20px); opacity: 0; }
  to { transform: scale(1) translateY(0); opacity: 1; }
}
```

## 📱 **Layout Patterns**

### Container System
```css
.container {
  @apply max-w-7xl mx-auto px-4 sm:px-6 lg:px-8;
}

.container-sm {
  @apply max-w-4xl mx-auto px-4;
}

.container-lg {
  @apply max-w-8xl mx-auto px-4;
}
```

### Grid Layouts
```css
/* 2 Column Grid */
.grid-2-col {
  @apply grid grid-cols-1 md:grid-cols-2 gap-6 lg:gap-8;
}

/* 3 Column Grid */
.grid-3-col {
  @apply grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6;
}

/* 4 Column Grid */
.grid-4-col {
  @apply grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6;
}
```

### Flexbox Patterns
```css
.flex-center {
  @apply flex items-center justify-center;
}

.flex-between {
  @apply flex items-center justify-between;
}

.flex-start {
  @apply flex items-center justify-start;
}

.flex-end {
  @apply flex items-center justify-end;
}
```

## 🎯 **Special Features**

### Loading Screen
```html
<div class="fixed inset-0 bg-animated flex-center z-50">
  <div class="relative">
    <!-- Floating Particles -->
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    
    <!-- Logo -->
    <div class="logo-bounce">
      <!-- SVG Logo Here -->
    </div>
    
    <!-- Progress Bar -->
    <div class="progress-bar mt-8">
      <div class="progress-fill"></div>
    </div>
    
    <!-- Loading Text -->
    <p class="text-white mt-4 text-center animate-pulse">Loading...</p>
  </div>
</div>
```

### Logo SVG Code
```html
<svg class="w-16 h-16 text-white" viewBox="0 0 64 64" fill="none">
  <path class="logo-path-1" d="M32 8L48 24H40V40H24V24H16L32 8Z" fill="currentColor" opacity="0.8"/>
  <path class="logo-path-2" d="M32 56L16 40H24V24H40V40H48L32 56Z" fill="currentColor" opacity="0.6"/>
  <path class="logo-path-3" d="M8 32L24 16V24H40V40H24V48L8 32Z" fill="currentColor" opacity="0.4"/>
</svg>
```

### Collapsible Sections
```css
.collapsible {
  @apply transition-all duration-300 ease-in-out overflow-hidden;
}

.collapsible-header {
  @apply cursor-pointer flex items-center justify-between p-4 bg-gray-50 hover:bg-gray-100 transition-colors duration-200;
}

.collapsible-content {
  @apply max-h-0 opacity-0 transition-all duration-300 ease-in-out;
}

.collapsible-content.open {
  @apply max-h-96 opacity-100;
}
```

## 📐 **Spacing & Sizing**

### Consistent Spacing Scale
```css
.spacing-xs { @apply p-2; }
.spacing-sm { @apply p-4; }
.spacing-md { @apply p-6; }
.spacing-lg { @apply p-8; }
.spacing-xl { @apply p-12; }

.margin-xs { @apply m-2; }
.margin-sm { @apply m-4; }
.margin-md { @apply m-6; }
.margin-lg { @apply m-8; }
.margin-xl { @apply m-12; }
```

### Gap Systems
```css
.gap-xs { @apply gap-2; }
.gap-sm { @apply gap-4; }
.gap-md { @apply gap-6; }
.gap-lg { @apply gap-8; }
.gap-xl { @apply gap-12; }
```

## 🎨 **Design Principles**

1. **Clean & Professional**: Minimalist design with clear hierarchy
2. **Trust & Reliability**: Professional color palette and consistent spacing
3. **User-Friendly**: Intuitive interactions with smooth animations
4. **Data-Focused**: Clear presentation of information and results
5. **Accessible**: High contrast ratios and keyboard navigation support
6. **Responsive**: Mobile-first approach with progressive enhancement

## 🚀 **Implementation Notes**

### Performance Optimization
- Use `transform` and `opacity` for animations (GPU accelerated)
- Implement `will-change` for elements that will animate
- Use `transform3d()` to force hardware acceleration
- Minimize layout thrashing with proper animation properties

### Animation Timing
- **Micro-interactions**: 0.1-0.3s for immediate feedback
- **Transitions**: 0.3-0.8s for smooth state changes
- **Loading animations**: 2-8s to reduce perceived wait time
- **Complex animations**: 1-3s for detailed sequences

### Browser Support
- Modern browsers with CSS Grid and Flexbox support
- Fallbacks for older browsers using progressive enhancement
- Graceful degradation for animation support

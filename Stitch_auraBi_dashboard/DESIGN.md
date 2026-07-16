---
name: AuraBI
colors:
  surface: '#0b1326'
  surface-dim: '#0b1326'
  surface-bright: '#31394d'
  surface-container-lowest: '#060e20'
  surface-container-low: '#131b2e'
  surface-container: '#171f33'
  surface-container-high: '#222a3d'
  surface-container-highest: '#2d3449'
  on-surface: '#dae2fd'
  on-surface-variant: '#c7c4d7'
  inverse-surface: '#dae2fd'
  inverse-on-surface: '#283044'
  outline: '#908fa0'
  outline-variant: '#464554'
  surface-tint: '#c0c1ff'
  primary: '#c0c1ff'
  on-primary: '#1000a9'
  primary-container: '#8083ff'
  on-primary-container: '#0d0096'
  inverse-primary: '#494bd6'
  secondary: '#d0bcff'
  on-secondary: '#3c0091'
  secondary-container: '#571bc1'
  on-secondary-container: '#c4abff'
  tertiary: '#4cd7f6'
  on-tertiary: '#003640'
  tertiary-container: '#009eb9'
  on-tertiary-container: '#002f38'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e1e0ff'
  primary-fixed-dim: '#c0c1ff'
  on-primary-fixed: '#07006c'
  on-primary-fixed-variant: '#2f2ebe'
  secondary-fixed: '#e9ddff'
  secondary-fixed-dim: '#d0bcff'
  on-secondary-fixed: '#23005c'
  on-secondary-fixed-variant: '#5516be'
  tertiary-fixed: '#acedff'
  tertiary-fixed-dim: '#4cd7f6'
  on-tertiary-fixed: '#001f26'
  on-tertiary-fixed-variant: '#004e5c'
  background: '#0b1326'
  on-background: '#dae2fd'
  surface-variant: '#2d3449'
typography:
  headline-xl:
    fontFamily: Outfit
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Outfit
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Outfit
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  headline-md:
    fontFamily: Outfit
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
  stats-lg:
    fontFamily: Outfit
    fontSize: 36px
    fontWeight: '700'
    lineHeight: 44px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  container-padding: 24px
  gutter: 20px
  card-gap: 16px
  section-margin: 48px
---

## Brand & Style

The design system focuses on a high-fidelity, futuristic aesthetic tailored for executive-level data synthesis. The brand personality is authoritative yet visionary, positioning the platform as an "intelligent lens" through which complex business data becomes clear and actionable.

The visual style is a refined execution of **Glassmorphism** set against a deep, technical backdrop. By utilizing multi-layered translucency and vibrant neon accents, the UI achieves a sense of depth and dimensionality that feels like a physical light-projection interface. The emotional response is one of precision, sophistication, and "state-of-the-art" reliability.

## Colors

The palette is anchored in a deep **Dark Slate (#0F172A)**, providing a high-contrast foundation for luminous elements. 

- **Primary Gradient:** A sophisticated transition from Indigo (#6366F1) to Violet (#8B5CF6) is used for high-importance actions and data highlights.
- **Accent Cyan:** Soft Cyan (#06B6D4) serves as a functional accent for positive trends, active states, and AI-driven insights.
- **Glass Surfaces:** Containers use a semi-transparent Slate tint with a 1px white border at low opacity (10%) to define edges against the dark background.

## Typography

This design system utilizes a dual-font approach to balance character with utility. **Outfit** is used for headlines and data hero numbers, providing a geometric, modern feel that aligns with the "futuristic" brand pillar. **Inter** is the workhorse for all body copy, tabular data, and interface labels, ensuring maximum legibility at small sizes.

Large display headings use tighter letter spacing to maintain a "locked-in" professional look, while labels utilize increased tracking and uppercase styling to denote hierarchy within dense data views.

## Layout & Spacing

The layout follows a **Fluid Grid** system designed to maximize the visibility of complex dashboards. 

- **Desktop:** 12-column grid with 24px margins. Elements should favor grouping into 3, 4, or 6-column modules to maintain symmetry.
- **Tablet:** 8-column grid with 20px margins. Sidebars should collapse into icons to prioritize canvas space.
- **Mobile:** 4-column grid with 16px margins. All glass cards stack vertically; horizontal scrolling is permitted only for data tables.

A consistent 8px base unit (4px for micro-adjustments) governs all padding and margins, ensuring a rhythmic, mathematical feel to the interface.

## Elevation & Depth

Depth in the design system is achieved through light and transparency rather than traditional drop shadows.

1.  **Backdrop Blur:** All primary containers must apply a `backdrop-filter: blur(12px)`.
2.  **Inner Glow:** To simulate thickness in the "glass," cards should feature a subtle 1px top-oriented inner shadow or border (`rgba(255,255,255,0.15)`).
3.  **Light Source:** Assume a light source from the top-center. Higher-elevation elements (like modals) receive a more pronounced background blur (24px) and a subtle Indigo-tinted outer glow (`0 20px 40px rgba(99, 102, 241, 0.1)`).
4.  **Z-Axis Hierarchy:** Background < Glass Cards < Hovered Cards < Modals/Popovers.

## Shapes

The shape language is consistently **Rounded (0.5rem)**. This provides a soft, organic contrast to the data-heavy content while maintaining a professional "software" feel. 

- **Cards/Containers:** 1rem (`rounded-lg`) for primary dashboard modules.
- **Buttons/Inputs:** 0.5rem for a standard, modern feel.
- **Status Pills:** Fully rounded (pill-shaped) to distinguish them from interactive buttons.
- **Data Points:** Small markers in charts should be circular to stand out against the linear grid lines.

## Components

### Buttons
- **Primary:** Gradient background (Indigo to Violet), white text, subtle pulse on hover.
- **Secondary:** Glass background with 1px border, text in Cyan or White.
- **Ghost:** No background, border appears only on hover.

### Glass Cards
The core container for all data. Must include the 12px blur, a semi-transparent slate fill, and the 1px white-tinted border. On hover, the card should translate -4px on the Y-axis and increase border opacity to 20%.

### Input Fields
Darker, solid background (`#1E293B`) to provide visual "wells" within the glass panels. Focus states use a 1px Cyan glow.

### Shimmer Loaders
Instead of static spinners, use a diagonal "sweep" shimmer that mimics light reflecting across glass. The gradient should be `transparent -> rgba(255,255,255,0.05) -> transparent`.

### Pulse Indicators
Small circular pips used for "Live" data or AI-processing states. Use the Cyan accent with a CSS animation that scales an outer ring from 100% to 200% size while fading out.

### Charts & Visualizations
Lines should be crisp with 2px widths. Area charts should use vertical gradients that fade from the primary Indigo into the background transparency.
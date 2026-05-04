// Pro Code Reviewer — Live Background Particle System v5.0
// Interactive constellation canvas with mouse-reactive particles

(function() {
  'use strict';

  // ─────────────────────────────────────────────
  // CONFIG
  // ─────────────────────────────────────────────
  const CONFIG = {
    particleCount: 80,
    connectionDistance: 120,
    mouseDistance: 150,
    particleColor: 'rgba(16, 185, 129, ', // emerald green base
    connectionColor: 'rgba(99, 102, 241, ', // indigo connections
    mouseColor: 'rgba(59, 130, 246, ', // blue mouse glow
    minSpeed: 0.3,
    maxSpeed: 1.0,
    minSize: 1.5,
    maxSize: 3.5,
  };

  // ─────────────────────────────────────────────
  // PARTICLE CLASS
  // ─────────────────────────────────────────────
  class Particle {
    constructor(canvasWidth, canvasHeight) {
      this.x = Math.random() * canvasWidth;
      this.y = Math.random() * canvasHeight;
      this.vx = (Math.random() - 0.5) * (CONFIG.maxSpeed - CONFIG.minSpeed) + CONFIG.minSpeed;
      this.vy = (Math.random() - 0.5) * (CONFIG.maxSpeed - CONFIG.minSpeed) + CONFIG.minSpeed;
      this.size = Math.random() * (CONFIG.maxSize - CONFIG.minSize) + CONFIG.minSize;
      this.baseAlpha = Math.random() * 0.5 + 0.3;
      this.alpha = this.baseAlpha;
      this.pulseOffset = Math.random() * Math.PI * 2;
    }

    update(canvasWidth, canvasHeight, mouse, time) {
      // Gentle pulsing alpha
      this.alpha = this.baseAlpha + Math.sin(time * 0.002 + this.pulseOffset) * 0.15;

      // Move
      this.x += this.vx;
      this.y += this.vy;

      // Wrap around edges
      if (this.x < -10) this.x = canvasWidth + 10;
      if (this.x > canvasWidth + 10) this.x = -10;
      if (this.y < -10) this.y = canvasHeight + 10;
      if (this.y > canvasHeight + 10) this.y = -10;

      // Mouse interaction — gentle attraction
      if (mouse.x !== null && mouse.y !== null) {
        const dx = mouse.x - this.x;
        const dy = mouse.y - this.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < CONFIG.mouseDistance && dist > 5) {
          const force = (CONFIG.mouseDistance - dist) / CONFIG.mouseDistance;
          this.vx += (dx / dist) * force * 0.02;
          this.vy += (dy / dist) * force * 0.02;
          // Clamp speed
          const speed = Math.sqrt(this.vx * this.vx + this.vy * this.vy);
          if (speed > CONFIG.maxSpeed * 2) {
            this.vx = (this.vx / speed) * CONFIG.maxSpeed * 2;
            this.vy = (this.vy / speed) * CONFIG.maxSpeed * 2;
          }
        }
      }
    }

    draw(ctx) {
      ctx.save();
      ctx.globalAlpha = this.alpha;
      ctx.fillStyle = CONFIG.particleColor + this.alpha + ')';
      ctx.shadowBlur = 8;
      ctx.shadowColor = CONFIG.particleColor + '0.5)';
      ctx.beginPath();
      ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  // ─────────────────────────────────────────────
  // PARTICLE SYSTEM
  // ─────────────────────────────────────────────
  class ConstellationSystem {
    constructor() {
      this.canvas = document.createElement('canvas');
      this.canvas.id = 'particle-canvas';
      this.canvas.style.cssText = `
        position: fixed;
        top: 0; left: 0;
        width: 100vw; height: 100vh;
        z-index: -1;
        pointer-events: none;
      `;
      document.body.appendChild(this.canvas);

      this.ctx = this.canvas.getContext('2d');
      this.particles = [];
      this.mouse = { x: null, y: null };
      this.animationId = null;
      this.time = 0;

      this.resize();
      this.initParticles();
      this.bindEvents();
      this.animate();
    }

    resize() {
      this.canvas.width = window.innerWidth;
      this.canvas.height = window.innerHeight;
    }

    initParticles() {
      this.particles = [];
      for (let i = 0; i < CONFIG.particleCount; i++) {
        this.particles.push(new Particle(this.canvas.width, this.canvas.height));
      }
    }

    bindEvents() {
      window.addEventListener('resize', () => {
        this.resize();
        this.initParticles();
      });

      window.addEventListener('mousemove', (e) => {
        this.mouse.x = e.clientX;
        this.mouse.y = e.clientY;
      });

      window.addEventListener('mouseleave', () => {
        this.mouse.x = null;
        this.mouse.y = null;
      });
    }

    drawConnections() {
      const ctx = this.ctx;
      for (let i = 0; i < this.particles.length; i++) {
        for (let j = i + 1; j < this.particles.length; j++) {
          const dx = this.particles[i].x - this.particles[j].x;
          const dy = this.particles[i].y - this.particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < CONFIG.connectionDistance) {
            const alpha = (1 - dist / CONFIG.connectionDistance) * 0.25;
            ctx.save();
            ctx.globalAlpha = alpha;
            ctx.strokeStyle = CONFIG.connectionColor + alpha * 2 + ')';
            ctx.lineWidth = 0.8;
            ctx.beginPath();
            ctx.moveTo(this.particles[i].x, this.particles[i].y);
            ctx.lineTo(this.particles[j].x, this.particles[j].y);
            ctx.stroke();
            ctx.restore();
          }
        }
      }
    }

    drawMouseGlow() {
      if (this.mouse.x === null || this.mouse.y === null) return;

      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = 0.15;
      const gradient = ctx.createRadialGradient(
        this.mouse.x, this.mouse.y, 0,
        this.mouse.x, this.mouse.y, CONFIG.mouseDistance
      );
      gradient.addColorStop(0, CONFIG.mouseColor + '0.3)');
      gradient.addColorStop(1, CONFIG.mouseColor + '0)');
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(this.mouse.x, this.mouse.y, CONFIG.mouseDistance, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    animate() {
      this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
      this.time += 16;

      for (const p of this.particles) {
        p.update(this.canvas.width, this.canvas.height, this.mouse, this.time);
        p.draw(this.ctx);
      }

      this.drawConnections();
      this.drawMouseGlow();

      this.animationId = requestAnimationFrame(() => this.animate());
    }

    destroy() {
      if (this.animationId) cancelAnimationFrame(this.animationId);
      this.canvas.remove();
    }
  }

  // ─────────────────────────────────────────────
  // INIT
  // ─────────────────────────────────────────────
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new ConstellationSystem());
  } else {
    new ConstellationSystem();
  }
})();

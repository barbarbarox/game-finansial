/**
 * lightingSystem.js — Dynamic Day/Sunset/Night Lighting, Streetlamp Illumination,
 * Building Window Glows & Night Fireflies for Life Journey v7!
 *
 * How it works (pixel-art friendly & high FPS):
 *  1. Uses a Phaser RenderTexture darkness veil pinned to the viewport that smoothly
 *     darkens the world during dusk (16:00-18:00) and night (18:00-05:00).
 *  2. Whenever night/dusk approaches (>= 17:15 or < 05:45), EVERY streetlamp and
 *     EVERY building window/lantern ERASES a soft radial light cutout from the darkness
 *     layer so lamps genuinely brighten the pixel streets and sidewalks around them!
 *  3. An additive warm glow sprite layer adds golden lamp halos, glowing window panes,
 *     and colorful neon glows (e.g., Game Center purple/cyan, Masjid warm amber).
 *  4. At night (18:15 - 04:45) on exterior maps, glowing pixel fireflies drift organically
 *     and blink softly near grass, trees, Home, and Masjid!
 */

export class LightingSystem {
  constructor(scene) {
    this.scene = scene;
    this._rt = null;
    this._lightSources = []; // { x, y, radius, color, intensity, type }
    this._glowSprites = [];
    this._windowGlowGfx = null;
    this._fireflies = [];
    this._isExterior = true;
    this._lastTimeOfDay = 480;
    this._nightFactor = 0;

    this._ensureLightTextures();
    this._createDarknessLayer();
  }

  _ensureLightTextures() {
    if (!this.scene.textures.exists('lj_light_radial')) {
      const size = 256;
      const canvas = document.createElement('canvas');
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext('2d');
      const g = ctx.createRadialGradient(size / 2, size / 2, 4, size / 2, size / 2, size / 2);
      g.addColorStop(0.0, 'rgba(255,255,255,1.0)');
      g.addColorStop(0.35, 'rgba(255,255,255,0.72)');
      g.addColorStop(0.7, 'rgba(255,255,255,0.22)');
      g.addColorStop(1.0, 'rgba(255,255,255,0.0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, size, size);
      this.scene.textures.addCanvas('lj_light_radial', canvas);
    }

    if (!this.scene.textures.exists('lj_firefly_glow')) {
      const size = 24;
      const canvas = document.createElement('canvas');
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext('2d');
      const g = ctx.createRadialGradient(12, 12, 1, 12, 12, 11);
      g.addColorStop(0.0, 'rgba(255,252,170,1.0)');
      g.addColorStop(0.3, 'rgba(210,245,115,0.75)');
      g.addColorStop(1.0, 'rgba(180,235,90,0.0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, size, size);
      this.scene.textures.addCanvas('lj_firefly_glow', canvas);
    }
  }

  _createDarknessLayer() {
    const viewW = this.scene.cameras.main.width || 960;
    const viewH = this.scene.cameras.main.height || 540;
    this._rt = this.scene.add.renderTexture(0, 0, viewW, viewH);
    this._rt.setOrigin(0, 0).setScrollFactor(0).setDepth(4500);

    // Reusable brush sprite for erasing light circles out of the darkness veil
    this._brush = this.scene.make.image({ key: 'lj_light_radial', add: false });
    this._brush.setOrigin(0.5, 0.5);

    this._windowGlowGfx = this.scene.add.graphics();
    this._windowGlowGfx.setDepth(4450);
  }

  /**
   * Configure lighting anchors whenever a new map is loaded.
   * Automatically reads streetlamps (`prop_street_lamp`), building `nightLights`,
   * and interior room lamps, plus spawns night fireflies on exterior maps!
   */
  configureForMap(layout) {
    this._clearMapLights();
    if (!layout) return;

    const ts = layout.world?.tileSize || 32;
    this._isExterior = layout.type !== 'interior';

    // 1. Exterior Streetlamps (from props)
    for (const p of layout.props || []) {
      if (p.assetId === 'prop_street_lamp') {
        const lx = p.x * ts + ts / 2;
        const ly = p.y * ts - 18; // lamp lantern top
        this._addLightSource(lx, ly, 130, 0xFFD97D, 0.45, 'lamp');
        this._addLightSource(lx, ly + 30, 105, 0xFFBE55, 0.25, 'lamp_ground');
      }
    }

    // 2. Building Window & Lantern Lights (explicitly defined in layout.nightLights)
    for (const nl of layout.nightLights || []) {
      const lx = nl.x * ts;
      const ly = nl.y * ts;
      const radius = nl.radius || 75;
      const color = typeof nl.color === 'string' ? parseInt(nl.color.replace('#', ''), 16) : (nl.color || 0xFFE08A);
      this._addLightSource(lx, ly, radius, color, nl.intensity ?? 0.36, 'window', nl.rect || null);
    }

    // 3. Interior warm indoor lamps (auto-placed near nakas/windows/rooms so interiors look cozy at night)
    if (!this._isExterior) {
      for (const fl of layout.floors || []) {
        const cx = (fl.x + fl.w / 2) * ts;
        const cy = (fl.y + fl.h / 2) * ts;
        const rad = Math.max(fl.w, fl.h) * ts * 0.65;
        this._addLightSource(cx, cy, rad, 0xFFE9B0, 0.16, 'interior_lamp');
      }
    }

    // 4. Night Fireflies on exterior maps (near trees, grass, Rumah, Masjid)
    if (this._isExterior) {
      this._spawnFireflies(layout, ts);
    }

    this.update(this._lastTimeOfDay, 0);
  }

  _addLightSource(x, y, radius, color, intensity, type, rect = null) {
    const glow = this.scene.add.image(x, y, 'lj_light_radial');
    glow.setOrigin(0.5, 0.5);
    glow.setDisplaySize(radius * 2, radius * 2);
    glow.setTint(color);
    glow.setBlendMode(Phaser.BlendModes.ADD);
    glow.setDepth(4510);
    glow.setAlpha(0);
    this._glowSprites.push(glow);

    this._lightSources.push({ x, y, radius, color, intensity, type, rect, glow });
  }

  _spawnFireflies(layout, ts) {
    const mapW = (layout.world?.widthTiles || 40) * ts;
    const mapH = (layout.world?.heightTiles || 24) * ts;

    // Seed organic spots around trees, bushes, Home & Masjid garden, plus scenic grass edges
    const anchors = [];
    for (const p of layout.props || []) {
      if (p.assetId?.includes('tree') || p.assetId?.includes('bush')) {
        anchors.push({ x: p.x * ts + 16, y: p.y * ts });
      }
    }

    const count = 24;
    for (let i = 0; i < count; i++) {
      let bx, by;
      if (anchors.length > 0 && i < anchors.length * 2) {
        const a = anchors[i % anchors.length];
        bx = a.x + (Math.random() - 0.5) * 90;
        by = a.y + (Math.random() - 0.5) * 70;
      } else {
        bx = 48 + Math.random() * (mapW - 96);
        by = 48 + Math.random() * (mapH - 96);
      }
      const sp = this.scene.add.image(bx, by, 'lj_firefly_glow');
      sp.setDepth(4520);
      sp.setBlendMode(Phaser.BlendModes.ADD);
      sp.setScale(0.45 + Math.random() * 0.45);
      sp.setAlpha(0);

      this._fireflies.push({
        sprite: sp,
        baseX: bx,
        baseY: by,
        phaseX: Math.random() * Math.PI * 2,
        phaseY: Math.random() * Math.PI * 2,
        phaseBlink: Math.random() * Math.PI * 2,
        speedX: 0.4 + Math.random() * 0.6,
        speedY: 0.35 + Math.random() * 0.55,
        blinkSpeed: 1.1 + Math.random() * 1.4,
        rangeX: 16 + Math.random() * 24,
        rangeY: 12 + Math.random() * 18
      });
    }
  }

  _clearMapLights() {
    for (const g of this._glowSprites) {
      if (g && !g.destroyed) g.destroy();
    }
    this._glowSprites = [];
    this._lightSources = [];

    for (const f of this._fireflies) {
      if (f.sprite && !f.sprite.destroyed) f.sprite.destroy();
    }
    this._fireflies = [];

    if (this._windowGlowGfx) {
      this._windowGlowGfx.clear();
    }
  }

  /**
   * Compute darkness tint, darkness alpha, lamp power (0..1), and firefly power (0..1)
   * from timeOfDay in minutes (0..1439).
   */
  _evaluateCycle(timeOfDay) {
    const hours = ((timeOfDay / 60) % 24 + 24) % 24;

    // Daytime (07:00 - 15:45): crystal clear daylight
    if (hours >= 7 && hours < 15.75) {
      return { color: 0x000000, alpha: 0, lampPower: 0, fireflyPower: 0 };
    }
    // Warm Sunset / Golden Dusk (15:45 - 18:00): orange-amber hue; lamps begin lighting at 17:15
    if (hours >= 15.75 && hours < 18) {
      const t = (hours - 15.75) / 2.25;
      const lamp = hours >= 17.15 ? Math.min(1, (hours - 17.15) / 0.85) : 0;
      return {
        color: t < 0.65 ? 0xB85624 : 0x262854,
        alpha: 0.05 + t * 0.34,
        lampPower: lamp,
        fireflyPower: 0
      };
    }
    // Early Night Transition (18:00 - 19:30): deep cozy blue twilight, lamps at full power, fireflies appear!
    if (hours >= 18 && hours < 19.5) {
      const t = (hours - 18) / 1.5;
      return {
        color: 0x0B1530,
        alpha: 0.38 + t * 0.24,
        lampPower: 1.0,
        fireflyPower: Math.min(1, t * 1.1)
      };
    }
    // Full Night (19:30 - 04:45): rich dark navy where lamps & building windows pop dramatically!
    if (hours >= 19.5 || hours < 4.75) {
      return {
        color: 0x081026,
        alpha: this._isExterior ? 0.62 : 0.26,
        lampPower: 1.0,
        fireflyPower: 1.0
      };
    }
    // Soft Dawn (04:45 - 07:00): night lifts smoothly, lamps dim out by 06:00
    const t = (hours - 4.75) / 2.25;
    return {
      color: t < 0.5 ? 0x162244 : 0xB8783C,
      alpha: Math.max(0, (1 - t) * (this._isExterior ? 0.56 : 0.22)),
      lampPower: Math.max(0, 1 - t * 1.5),
      fireflyPower: Math.max(0, 1 - t * 2.5)
    };
  }

  /**
   * Call every frame in World.update(time, delta) to animate fireflies,
   * flicker lamp halos softly, and keep light cutouts aligned with camera scroll!
   */
  update(timeOfDay, delta = 16, elapsedMs = 0) {
    this._lastTimeOfDay = timeOfDay ?? this._lastTimeOfDay;
    const cycle = this._evaluateCycle(this._lastTimeOfDay);
    this._nightFactor = cycle.lampPower;

    const cam = this.scene.cameras.main;
    const scrollX = cam.scrollX || 0;
    const scrollY = cam.scrollY || 0;
    const sec = (elapsedMs || performance.now()) / 1000;

    // 1. Redraw viewport darkness RenderTexture & erase radial light holes!
    if (this._rt) {
      this._rt.clear();
      if (cycle.alpha > 0.01) {
        this._rt.fill(cycle.color, cycle.alpha);

        // Erase light holes for streetlamps & building lights when lamps are ON
        if (cycle.lampPower > 0.02) {
          for (const ls of this._lightSources) {
            const sx = ls.x - scrollX;
            const sy = ls.y - scrollY;
            if (sx < -ls.radius * 2 || sx > cam.width + ls.radius * 2 ||
                sy < -ls.radius * 2 || sy > cam.height + ls.radius * 2) {
              continue;
            }
            const pulse = 1 + Math.sin(sec * 2.2 + ls.x * 0.03) * 0.03;
            const r = ls.radius * pulse * (0.65 + 0.35 * cycle.lampPower);
            this._brush.setDisplaySize(r * 2, r * 2);
            this._brush.setAlpha(Math.min(1, cycle.lampPower * 0.92));
            this._rt.erase(this._brush, sx, sy);
          }

          // Subtle soft personal lantern aura around player so character always stays legible at night
          const pl = this.scene._player;
          if (pl?.sprite) {
            const px = pl.sprite.x - scrollX;
            const py = pl.sprite.y - 24 - scrollY;
            this._brush.setDisplaySize(130, 130);
            this._brush.setAlpha(0.45 * cycle.lampPower);
            this._rt.erase(this._brush, px, py);
          }
        }
      }
    }

    // 2. Update warm additive halos & crisp lit pixel window rectangles!
    if (this._windowGlowGfx) {
      this._windowGlowGfx.clear();
      if (cycle.lampPower > 0.05) {
        for (const ls of this._lightSources) {
          const pulse = 0.94 + Math.sin(sec * 2.5 + ls.x * 0.05) * 0.06;
          ls.glow.setAlpha(ls.intensity * cycle.lampPower * pulse);

          if (ls.rect) {
            const ts = 32;
            this._windowGlowGfx.fillStyle(ls.color, 0.55 * cycle.lampPower);
            this._windowGlowGfx.fillRect(
              ls.rect.x * ts,
              ls.rect.y * ts,
              ls.rect.w * ts,
              ls.rect.h * ts
            );
          }
        }
      } else {
        for (const ls of this._lightSources) {
          ls.glow.setAlpha(0);
        }
      }
    }

    // 3. Animate glowing pixel fireflies on exterior maps at night!
    for (const f of this._fireflies) {
      if (cycle.fireflyPower <= 0.02) {
        f.sprite.setAlpha(0);
        continue;
      }
      const nx = f.baseX + Math.sin(sec * f.speedX + f.phaseX) * f.rangeX;
      const ny = f.baseY + Math.cos(sec * f.speedY + f.phaseY) * f.rangeY;
      f.sprite.setPosition(nx, ny);
      // Organic blinking pulse (sometimes dim, sometimes softly glowing!)
      const blink = Math.max(0, Math.sin(sec * f.blinkSpeed + f.phaseBlink));
      f.sprite.setAlpha(cycle.fireflyPower * (0.12 + 0.88 * blink * blink));
    }
  }

  isNight() {
    return this._nightFactor >= 0.5;
  }

  destroy() {
    this._clearMapLights();
    if (this._rt) this._rt.destroy();
    if (this._brush) this._brush.destroy();
    if (this._windowGlowGfx) this._windowGlowGfx.destroy();
  }
}

// <pixel-cloud>: the cloud as an HTML tag. Import this file once, then:
//
//   <pixel-cloud size="tiny" anim="wave" color="peach" scale="4"></pixel-cloud>
//
// Attributes (all optional, all live):
//   size   default | tiny                      anim   any animation name (default idle)
//   color  a colorway name                     scale  whole-number enlargement (default 2, or 4 for tiny)
//   item   a built-in item name, for the pick-up animations
//   dir    a direction to face (down, down-right, right ... down-left)
//   once   play the animation once, then stand   paused   freeze it
// The tag's `cloud` property is the createCloud() object, for scripting.

import { createCloud } from './cloud.js';

class PixelCloud extends HTMLElement {
  static get observedAttributes() { return ['size', 'anim', 'color', 'scale', 'item', 'dir', 'once', 'paused']; }
  constructor() {
    super();
    const root = this.attachShadow({ mode: 'open' });
    root.innerHTML = '<style>:host{display:inline-block;line-height:0}canvas{image-rendering:pixelated;image-rendering:crisp-edges}</style><canvas part="canvas"></canvas>';
    this.canvas = root.querySelector('canvas');
    this.ctx = this.canvas.getContext('2d');
    this.cloud = createCloud({ size: this.getAttribute('size') || 'default' });
    this.tick = this.tick.bind(this);
  }
  connectedCallback() { this.apply(); this.raf = requestAnimationFrame(this.tick); }
  disconnectedCallback() { cancelAnimationFrame(this.raf); }
  attributeChangedCallback() { if (this.isConnected) this.apply(); }
  apply() {
    const c = this.cloud, size = this.getAttribute('size') || 'default';
    if (c.size !== size) c.setSize(size);
    c.setColor(this.getAttribute('color') || 'babyblue');
    c.setItem(this.getAttribute('item') || null);
    const dir = this.getAttribute('dir'), anim = this.getAttribute('anim');
    if (anim) c.play(anim, this.hasAttribute('once') ? { once: true } : { once: undefined, restart: false });
    else c.face(dir || 'down');
    if (anim && dir && anim === 'walk') c.play(`walk-${dir}`);
    const scale = Math.max(1, parseInt(this.getAttribute('scale') || (size === 'tiny' ? '4' : '2'), 10));
    this.scale = scale;
    this.canvas.width = c.width * scale; this.canvas.height = c.height * scale;
  }
  tick() {
    this.raf = requestAnimationFrame(this.tick);
    if (this.hasAttribute('paused')) return;
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    this.cloud.draw(this.ctx, this.canvas.width / 2, this.canvas.height, { scale: this.scale });
  }
}
if (!customElements.get('pixel-cloud')) customElements.define('pixel-cloud', PixelCloud);
export default PixelCloud;

// Types for pixel-cloud (src/cloud.js).

export type Size = 'default' | 'tiny';
export type Direction = 'down' | 'down-right' | 'right' | 'up-right' | 'up' | 'up-left' | 'left' | 'down-left';
export type Group = 'basic' | 'emote' | 'expression' | 'pickup' | 'walk' | 'face' | 'carry-walk' | 'carry-face' | 'turn';
export interface CustomColor { light?: string; mid?: string; shade?: string; mouth?: string; limbs?: string }
export type Color = string | CustomColor;
export type ItemSource = string | CanvasImageSource | null;

export interface CloudOptions {
  size?: Size;
  color?: Color;
  item?: ItemSource;
  anim?: string;
  /** A clock in milliseconds (default performance.now). */
  now?: () => number;
}
export interface PlayOptions {
  /** Stop at the end instead of looping (each animation has a sensible default). */
  once?: boolean;
  /** What to play when a play-once animation ends: a name, or a function. Default: stand. */
  then?: string | ((cloud: Cloud) => void);
  /** Restart a looping animation that is already playing. */
  restart?: boolean;
}
export interface Anchor { x: number; y: number; front: boolean }

export interface Cloud {
  readonly size: Size;
  readonly width: number;
  readonly height: number;
  readonly animation: string;
  readonly facing: Direction;
  /** True while a play-once animation runs. */
  readonly busy: boolean;
  /** True while it carries the item on its head (after keep-item); walking and standing then carry it. */
  readonly carrying: boolean;
  play(name: string, opts?: PlayOptions): Cloud;
  /** Walk toward (dx, dy) in 8 directions, or stand when both are 0. While carrying, the item rides on
   *  its head. Waits during play-once animations and while showing an item. Returns the direction. */
  move(dx: number, dy: number): Direction;
  face(dir: Direction): Cloud;
  setColor(color: Color): Cloud;
  setItem(item: ItemSource): Cloud;
  setCarrying(on: boolean): Cloud;
  setSize(size: Size): Cloud;
  /** Where the carried item goes in this frame (frame pixels; bottom centre), or null. */
  anchor(time?: number): Anchor | null;
  /** The current frame as a canvas. */
  frame(time?: number): HTMLCanvasElement | OffscreenCanvas;
  /** Draw with the feet at (x, y). */
  draw(ctx: CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D, x: number, y: number, opts?: { scale?: number; time?: number }): void;
}

export function createCloud(opts?: CloudOptions): Cloud;
/** Draw a built-in item on its own, bottom centre at (x, y). */
export function drawItem(ctx: CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D, name: string, x: number, y: number, opts?: { size?: Size; scale?: number }): void;
export function animationNames(size?: Size, group?: Group): string[];
export function directionFor(dx: number, dy: number, fallback?: Direction): Direction;
export function paletteFor(color?: Color): Record<string, [number, number, number]>;
export const SIZES: Record<Size, unknown>;
export const COLORWAYS: string[];
export const DIRECTIONS: Direction[];
export const ITEMS: string[];

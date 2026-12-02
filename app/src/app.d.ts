import type { Prefs } from '$lib/types';
declare global {
  namespace App {
    interface Locals { prefs: Prefs }
  }
}
export {};

export interface Playback {
  index: number
  total: number
  playing: boolean
  speed: number
}
export type Action =
  | { type: 'load'; total: number }
  | { type: 'seek'; index: number }
  | { type: 'speed'; speed: number }
  | { type: 'next' | 'previous' | 'play' | 'pause' | 'tick' | 'reset' }
export const initialPlayback: Playback = { index: 0, total: 0, playing: false, speed: 1 }
export function playbackReducer(state: Playback, action: Action): Playback {
  const last = Math.max(0, state.total - 1)
  switch (action.type) {
    case 'load':
      return { ...state, index: 0, total: Math.max(0, action.total), playing: false }
    case 'seek':
      return {
        ...state,
        index: Math.max(0, Math.min(last, Math.round(action.index))),
        playing: false,
      }
    case 'next':
      return { ...state, index: Math.min(last, state.index + 1), playing: false }
    case 'previous':
      return { ...state, index: Math.max(0, state.index - 1), playing: false }
    case 'reset':
      return { ...state, index: 0, playing: false }
    case 'pause':
      return { ...state, playing: false }
    case 'play':
      return { ...state, index: state.index === last ? 0 : state.index, playing: state.total > 1 }
    case 'tick':
      return { ...state, index: Math.min(last, state.index + 1), playing: state.index + 1 < last }
    case 'speed':
      return { ...state, speed: Math.max(0.25, Math.min(4, action.speed)) }
  }
}

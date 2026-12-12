import Editor, { loader } from '@monaco-editor/react'
import * as monaco from 'monaco-editor/editor/editor.api'
import 'monaco-editor/languages/definitions/go/register'
import EditorWorker from 'monaco-editor/editor/editor.worker?worker'
;(self as unknown as { MonacoEnvironment: unknown }).MonacoEnvironment = {
  getWorker: () => new EditorWorker(),
}
loader.config({ monaco })
export default function GoEditor({
  value,
  onChange,
}: {
  value: string
  onChange: (value: string) => void
}) {
  return (
    <Editor
      height="100%"
      language="go"
      value={value}
      onChange={(v) => onChange(v || '')}
      theme="algotrace"
      beforeMount={(m) =>
        m.editor.defineTheme('algotrace', {
          base: 'vs',
          inherit: true,
          rules: [
            { token: 'comment', foreground: '73768D' },
            { token: 'keyword', foreground: '6540BF' },
            { token: 'string', foreground: '086E64' },
            { token: 'number', foreground: 'A34B2C' },
          ],
          colors: {
            'editor.background': '#FDFDFF',
            'editor.foreground': '#322E4A',
            'editor.lineHighlightBackground': '#F1EFFC',
            'editorLineNumber.foreground': '#9491A7',
            'editorLineNumber.activeForeground': '#6246C2',
            'editor.selectionBackground': '#E3DDFF',
            'editorCursor.foreground': '#6540BF',
            'editorIndentGuide.background1': '#E8E6F2',
          },
        })
      }
      loading={
        <div className="loading-state">
          <span className="loading-orbit" />
          正在打开本地编辑器…
        </div>
      }
      options={{
        fontSize: 14,
        lineHeight: 24,
        fontFamily: '"SFMono-Regular",Consolas,monospace',
        minimap: { enabled: false },
        padding: { top: 20, bottom: 20 },
        scrollBeyondLastLine: false,
        automaticLayout: true,
        tabSize: 4,
        wordWrap: 'on',
        smoothScrolling: true,
        overviewRulerLanes: 0,
        hideCursorInOverviewRuler: true,
        renderLineHighlight: 'line',
        quickSuggestions: false,
        contextmenu: true,
        ariaLabel: 'Go 代码编辑器',
      }}
    />
  )
}

import Markdown, { Components } from 'react-markdown'
import remarkGfm from 'remark-gfm'

const heading: Components['h1'] = ({ children }) => <h3 className="font-semibold text-base mt-1">{children}</h3>

const components: Components = {
  h1: heading,
  h2: heading,
  h3: heading,
  h4: heading,
  ul: ({ children }) => <ul className="list-disc pl-5 space-y-1">{children}</ul>,
  ol: ({ children, start }) => <ol start={start} className="list-decimal pl-5 space-y-1">{children}</ol>,
  hr: () => <hr className="border-gray-300" />,
  a: ({ children, href }) => (
    <a href={href} target="_blank" rel="noopener noreferrer" className="text-brand-700 underline">{children}</a>
  ),
  code: ({ children }) => <code className="font-mono text-xs bg-gray-200 rounded px-1">{children}</code>,
  table: ({ children }) => (
    <div className="overflow-x-auto rounded-lg border border-gray-200 bg-white">
      <table className="w-full text-left">{children}</table>
    </div>
  ),
  th: ({ children }) => <th className="px-3 py-2 font-semibold bg-gray-50">{children}</th>,
  td: ({ children }) => <td className="px-3 py-2 border-t border-gray-100 align-top">{children}</td>,
}

/** Shows an AI answer with its formatting (bold, lists, tables). Raw HTML and images are never rendered. */
export default function ChatMarkdown({ text }: { text: string }) {
  return (
    <div className="space-y-3 leading-relaxed">
      <Markdown remarkPlugins={[remarkGfm]} disallowedElements={['img']} components={components}>{text}</Markdown>
    </div>
  )
}

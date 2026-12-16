import { Fragment, type ReactNode } from "react"

/**
 * Lightweight, zero-dependency Markdown renderer supporting headings, bold/italic,
 * inline & fenced code, bullet/numbered lists, horizontal rules, <br> breaks,
 * and GFM-style tables.
 */

function renderInline(text: string): ReactNode[] {
  const segments = text.split(/<br\s*\/?>/gi)
  const output: ReactNode[] = []

  segments.forEach((segment, segIdx) => {
    if (segIdx > 0) {
      output.push(<br key={`br-${segIdx}`} />)
    }
    const tokenRe = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g
    let lastIdx = 0
    let match: RegExpExecArray | null

    while ((match = tokenRe.exec(segment)) !== null) {
      if (match.index > lastIdx) {
        output.push(segment.slice(lastIdx, match.index))
      }
      const token = match[0]
      const key = `${segIdx}-${match.index}`
      if (token.startsWith("`") && token.endsWith("`")) {
        output.push(
          <code
            key={key}
            className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-xs text-slate-800"
          >
            {token.slice(1, -1)}
          </code>,
        )
      } else if (token.startsWith("**") && token.endsWith("**")) {
        output.push(
          <strong key={key} className="font-semibold text-slate-900">
            {token.slice(2, -2)}
          </strong>,
        )
      } else if (token.startsWith("*") && token.endsWith("*")) {
        output.push(
          <em key={key} className="italic">
            {token.slice(1, -1)}
          </em>,
        )
      }
      lastIdx = match.index + token.length
    }

    if (lastIdx < segment.length) {
      output.push(segment.slice(lastIdx))
    }
  })

  return output
}

function splitTableRow(line: string): string[] {
  return line
    .trim()
    .replace(/^\|/, "")
    .replace(/\|$/, "")
    .split("|")
    .map((cell) => cell.trim())
}

function isTableSeparator(line: string): boolean {
  const trimmed = line.trim()
  if (!trimmed.includes("|")) return false
  const cells = splitTableRow(trimmed)
  return cells.length > 0 && cells.every((c) => /^:?-{2,}:?$/.test(c))
}

function isBulletLine(line: string): boolean {
  return /^\s*(?:[-*•])\s+/.test(line)
}

function isOrderedLine(line: string): boolean {
  return /^\s*\d+\.\s+/.test(line)
}

export default function MarkdownContent({ text }: { text: string }) {
  const lines = text.replace(/\r\n/g, "\n").split("\n")
  const blocks: ReactNode[] = []
  let i = 0

  while (i < lines.length) {
    const line = lines[i]
    const trimmed = line.trim()

    if (!trimmed) {
      i += 1
      continue
    }

    // Fenced code block
    if (trimmed.startsWith("```")) {
      const codeLines: string[] = []
      i += 1
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        codeLines.push(lines[i])
        i += 1
      }
      i += 1
      blocks.push(
        <pre
          key={`code-${i}`}
          className="overflow-x-auto rounded-lg bg-slate-900 p-3 font-mono text-xs text-slate-100"
        >
          <code>{codeLines.join("\n")}</code>
        </pre>,
      )
      continue
    }

    // Horizontal rule
    if (/^(?:-{3,}|\*{3,})$/.test(trimmed)) {
      blocks.push(<hr key={`hr-${i}`} className="my-2 border-slate-200" />)
      i += 1
      continue
    }

    // Heading
    const headingMatch = /^(#{1,4})\s+(.+)$/.exec(trimmed)
    if (headingMatch) {
      const level = headingMatch[1].length
      const content = renderInline(headingMatch[2])
      const classes =
        level === 1
          ? "text-base font-bold text-slate-900 mt-1"
          : level === 2
            ? "text-sm font-bold text-slate-900 mt-1"
            : "text-sm font-semibold text-slate-800 mt-1"
      blocks.push(
        <div key={`h-${i}`} className={classes}>
          {content}
        </div>,
      )
      i += 1
      continue
    }

    // Markdown table
    if (trimmed.includes("|") && i + 1 < lines.length && isTableSeparator(lines[i + 1])) {
      const headers = splitTableRow(trimmed)
      i += 2
      const rows: string[][] = []
      while (i < lines.length && lines[i].trim().includes("|") && lines[i].trim() !== "") {
        rows.push(splitTableRow(lines[i]))
        i += 1
      }
      blocks.push(
        <div key={`tbl-${i}`} className="my-1 overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="bg-slate-50 text-slate-700">
              <tr>
                {headers.map((h, idx) => (
                  <th key={idx} className="border-b border-slate-200 px-3 py-2 font-semibold">
                    {renderInline(h)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rows.map((row, rIdx) => (
                <tr key={rIdx} className="align-top odd:bg-white even:bg-slate-50/40">
                  {headers.map((_, cIdx) => (
                    <td key={cIdx} className="px-3 py-2 text-slate-700">
                      {renderInline(row[cIdx] ?? "")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>,
      )
      continue
    }

    // Unordered list
    if (isBulletLine(line)) {
      const items: string[] = []
      while (i < lines.length && isBulletLine(lines[i])) {
        items.push(lines[i].replace(/^\s*(?:[-*•])\s+/, ""))
        i += 1
      }
      blocks.push(
        <ul key={`ul-${i}`} className="list-disc space-y-1 pl-5 text-slate-700">
          {items.map((item, idx) => (
            <li key={idx}>{renderInline(item)}</li>
          ))}
        </ul>,
      )
      continue
    }

    // Ordered list
    if (isOrderedLine(line)) {
      const items: string[] = []
      while (i < lines.length && isOrderedLine(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+\.\s+/, ""))
        i += 1
      }
      blocks.push(
        <ol key={`ol-${i}`} className="list-decimal space-y-1 pl-5 text-slate-700">
          {items.map((item, idx) => (
            <li key={idx}>{renderInline(item)}</li>
          ))}
        </ol>,
      )
      continue
    }

    // Paragraph (consume until blank line or structural block)
    const paraLines: string[] = []
    while (
      i < lines.length &&
      lines[i].trim() !== "" &&
      !lines[i].trim().startsWith("```") &&
      !/^(#{1,4})\s+/.test(lines[i].trim()) &&
      !/^(?:-{3,}|\*{3,})$/.test(lines[i].trim()) &&
      !isBulletLine(lines[i]) &&
      !isOrderedLine(lines[i]) &&
      !(lines[i].trim().includes("|") && i + 1 < lines.length && isTableSeparator(lines[i + 1]))
    ) {
      paraLines.push(lines[i])
      i += 1
    }
    blocks.push(
      <p key={`p-${i}`} className="text-slate-700">
        {paraLines.map((pl, idx) => (
          <Fragment key={idx}>
            {idx > 0 && <br />}
            {renderInline(pl)}
          </Fragment>
        ))}
      </p>,
    )
  }

  return <div className="space-y-2.5">{blocks}</div>
}

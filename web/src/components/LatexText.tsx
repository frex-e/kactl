import { memo, type ReactNode } from 'react'
import { latexToHtml } from '../lib/latex'

export const LatexText = memo(function LatexText({
  text,
  className,
  as: Tag = 'div',
}: {
  text: string
  className?: string
  as?: 'div' | 'span' | 'p'
}): ReactNode {
  if (!text) return null
  const html = latexToHtml(text)
  return (
    <Tag
      className={className ? `latex-text ${className}` : 'latex-text'}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  )
})

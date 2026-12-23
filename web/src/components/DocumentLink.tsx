import { createContext, useContext, type ComponentProps } from 'react'

const Prefix = createContext('#/')
export const DocumentPath = Prefix.Provider

/** Keep deep links in the reader's current single-chapter or continuous view. */
export function DocumentLink({ to, ...props }: ComponentProps<'a'> & { to: string }) {
  const prefix = useContext(Prefix)
  return <a {...props} href={prefix + to} />
}

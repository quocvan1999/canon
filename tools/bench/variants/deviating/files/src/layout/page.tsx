import type { ReactNode } from "react";

type Props = { children?: ReactNode };
type HeaderProps = { breadcrumb?: { label: string }[]; right?: ReactNode };

export function Page({ children }: Props) {
  return <div>{children}</div>;
}

Page.Header = ({ right }: HeaderProps) => <header>{right}</header>;
Page.Content = ({ children }: Props) => <main>{children}</main>;
Page.Footer = ({ children }: Props) => <footer>{children}</footer>;

import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'QuantumOS.ai - نظام الذكاء الاصطناعي الشخصي',
  description: 'نظام ذكاء اصطناعي شخصي متقدم مع قدرات RAG للفهم والاسترجاع الذكي',
  keywords: 'ذكاء اصطناعي, RAG, نظام شخصي, QuantumOS.ai',
  authors: [{ name: 'QuantumOS.ai Team' }],
  viewport: 'width=device-width, initial-scale=1',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ar" dir="rtl">
      <body className={`${inter.className} antialiased`}>
        {children}
      </body>
    </html>
  )
}
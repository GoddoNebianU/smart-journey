import * as React from "react"
import * as ToastPrimitive from "@radix-ui/react-toast"
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

const toastVariants = cva(
  "group pointer-events-auto relative flex w-full items-center justify-between space-x-4 overflow-hidden rounded-md border p-6 pr-8 shadow-lg transition-all",
  {
    variants: {
      variant: {
        default: "bg-background text-foreground border-border",
        destructive:
          "destructive group border-destructive bg-destructive text-destructive-foreground",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
)

type ToastProps = React.ComponentPropsWithoutRef<typeof ToastPrimitive.Root> &
  VariantProps<typeof toastVariants> & { title?: string; description?: string }

const Toast = ({ variant, title, description, ...props }: ToastProps) => (
  <ToastPrimitive.Root {...props}>
    <div className={cn(toastVariants({ variant }))}>
      <div className="grid gap-1">
        {title && <ToastPrimitive.Title className="text-sm font-semibold">{title}</ToastPrimitive.Title>}
        {description && <ToastPrimitive.Description className="text-sm opacity-90">{description}</ToastPrimitive.Description>}
      </div>
      <ToastPrimitive.Close className="absolute right-2 top-2 rounded-md p-1 text-foreground/50 opacity-0 transition-opacity hover:text-foreground focus:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2">
        <svg className="h-4 w-4" fill="none" height="24" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" viewBox="0 0 24 24" width="24">
          <path d="M18 6L6 18"></path>
          <path d="M6 6l12 12"></path>
        </svg>
      </ToastPrimitive.Close>
    </div>
  </ToastPrimitive.Root>
)

const ToastAction = ToastPrimitive.Action

const ToastClose = ToastPrimitive.Close

const ToastTitle = ToastPrimitive.Title

const ToastDescription = ToastPrimitive.Description

const ToastViewport = ({ children, ...props }: React.ComponentPropsWithoutRef<typeof ToastPrimitive.Viewport>) => (
  <ToastPrimitive.Viewport
    className="fixed bottom-0 right-0 z-[100] flex flex-col p-4 space-y-2 w-full max-w-[420px] items-end"
    {...props}
  >
    {children}
  </ToastPrimitive.Viewport>
)

export { Toast, ToastAction, ToastClose, ToastTitle, ToastDescription, ToastViewport }
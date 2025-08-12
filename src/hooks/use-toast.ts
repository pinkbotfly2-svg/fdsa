import { toast as sonnerToast } from "sonner";

export const toast = ({ title, description, variant, duration = 4000 }: {
  title?: string;
  description?: string;
  variant?: "default" | "destructive";
  duration?: number;
}) => {
  if (variant === "destructive") {
    sonnerToast.error(title || "Error", {
      description,
      duration,
    });
  } else {
    sonnerToast.success(title || "Success", {
      description,
      duration,
    });
  }
};

export { toast as useToast };
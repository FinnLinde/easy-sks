import { cn } from "@/lib/utils";

const IMAGE_MARKER = /\[image:\s*(sks_images\/[\w.-]+)\]/;

export function CardText({ text, className }: { text: string; className?: string }) {
  // split() with a capture group alternates between text and image paths.
  const parts = text.split(IMAGE_MARKER);

  return (
    <div className={cn("space-y-3", className)}>
      {parts.map((part, index) => {
        if (index % 2 === 1) {
          return (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              key={index}
              src={`/${part}`}
              alt="Abbildung aus dem amtlichen Fragenkatalog"
              className="max-w-full rounded bg-white p-2"
            />
          );
        }
        const content = part.trim();
        return content ? (
          <p key={index} className="whitespace-pre-line">
            {content}
          </p>
        ) : null;
      })}
    </div>
  );
}

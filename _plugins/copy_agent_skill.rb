# Copy SKILL.md as a static Markdown file so coding agents can download the
# skill with its YAML front matter intact. Jekyll otherwise converts it to HTML.
require "fileutils"

Jekyll::Hooks.register :site, :post_write do |site|
  source = site.in_source_dir("SKILL.md")
  next unless File.file?(source)

  content = File.read(source)
  # Remove Jekyll-only front matter keys; keep name/description for agents.
  content = content.gsub(/^(layout|sitemap|nav_exclude):.*\n/, "")

  File.write(site.in_dest_dir("SKILL.md"), content)
  FileUtils.rm_f(site.in_dest_dir("SKILL.html"))
end

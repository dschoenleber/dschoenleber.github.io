# frozen_string_literal: true

require 'nokogiri'
require 'pathname'
require 'uri'
require 'yaml'

root = Pathname.new(ARGV.fetch(0, '_site')).expand_path
config = YAML.safe_load_file(File.expand_path('../../_config.yml', __dir__))
site = URI(config.fetch('url'))
base_path = ENV.fetch('PAGES_BASE_PATH', config.fetch('baseurl', '')).sub(%r{/+$}, '')

errors = %w[index.html 404.html feed.xml sitemap.xml].filter_map do |file|
  "Missing generated file: #{file}" unless (root / file).file?
end
pages = root.glob('**/*.html').sort

pages.each do |page|
  relative = page.relative_path_from(root).to_s
  route = relative.sub(%r{(^|/)index\.html$}, '\\1')
  page_url = URI.join(site, "#{base_path}/#{URI::DEFAULT_PARSER.escape(route)}")
  html = Nokogiri::HTML5(File.read(page, encoding: 'UTF-8'))

  html.css('a[href], link[href], img[src], script[src]').each do |node|
    reference = (node['href'] || node['src']).strip
    next if reference.empty? || reference.start_with?('#')

    target = URI.join(page_url, reference)
    next unless target.is_a?(URI::HTTP) && target.host == site.host

    path = URI::DEFAULT_PARSER.unescape(target.path)
    if path == base_path || path.start_with?("#{base_path}/") || path.empty?
      relative_path = path.delete_prefix(base_path).delete_prefix('/')
      file = (root / relative_path).cleanpath
      if file == root || file.to_s.start_with?("#{root}/")
        next if file.file? || (file / 'index.html').file?
      end
    end
    errors << "#{relative}: missing target for #{reference.inspect}"
  rescue URI::InvalidURIError
    errors << "#{relative}: invalid URL #{reference.inspect}"
  end
end

abort errors.uniq.join("\n") unless errors.empty?

puts "Checked required outputs and local links/assets across #{pages.length} HTML pages."

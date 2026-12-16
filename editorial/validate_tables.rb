#!/usr/bin/env ruby
# frozen_string_literal: true

require 'asciidoctor'
require 'optparse'
require 'pathname'

options = { max_columns: 3 }
parser = OptionParser.new do |opts|
  opts.banner = 'Usage: validate_tables.rb [options]'
  opts.on('--document PATH', 'Manuscript entry point') { |value| options[:document] = Pathname(value) }
  opts.on('--base-dir PATH', 'Directory used to resolve includes') { |value| options[:base_dir] = Pathname(value) }
  opts.on('--max-columns N', Integer, 'Maximum effective columns') { |value| options[:max_columns] = value }
end
parser.parse!

abort('--document is required') unless options[:document]

document = options[:document].expand_path
base_dir = (options[:base_dir] || document.dirname).expand_path
unless document.file?
  warn "table validator: document not found: #{document}"
  exit 2
end

ast = Asciidoctor.load_file(document.to_s,
                            safe: :safe,
                            base_dir: base_dir.to_s,
                            sourcemap: true,
                            header_footer: false)
tables = ast.find_by(context: :table)
violations = tables.filter_map do |table|
  columns = table.columns.length
  next if columns <= options[:max_columns]

  location = table.source_location
  path = location&.path || document.to_s
  path_object = Pathname(path)
  path = path_object.relative_path_from(base_dir).to_s if path_object.absolute? && path_object.to_s.start_with?(base_dir.to_s)
  line = location&.lineno || '?'
  "#{path}:#{line}: tabela possui #{columns} colunas efetivas (máximo #{options[:max_columns]})"
end

if violations.empty?
  puts "table validation: OK (#{tables.length} tabelas; máximo #{options[:max_columns]} colunas)"
  exit 0
end

violations.each { |violation| warn violation }
warn "table validation: #{violations.length} violação(ões)"
exit 1

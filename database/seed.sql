INSERT INTO blocks (block, street, town) VALUES
  ('528', 'JURONG WEST ST 52', 'Jurong West'),
  ('101', 'ANG MO KIO AVE 3',  'Ang Mo Kio'),
  ('201', 'TAMPINES ST 21',    'Tampines')
ON CONFLICT DO NOTHING;
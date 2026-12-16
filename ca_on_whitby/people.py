from utils import CanadianPerson as Person
from utils import CanadianScraper

from pupa.scrape.schemas.person import schema as person_schema

COUNCIL_PAGE = "https://www.whitby.ca/town-hall/mayor-and-council"
NAME_RE = person_schema["properties"]["name"]["pattern"]


class WhitbyPersonScraper(CanadianScraper):
    def scrape(self):
        regional_councillor_seat_number = 1
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath('//p[@class="tab "]/a')

        assert len(councillors), "No councillors found"

        for councillor in councillors:
            name = councillor.text_content().strip().replace("\xa0", " ")
            
            try:
              if "Mayor" in name:
                  role = "Mayor"
                  district = "Whitby"
                  name = name.replace("Mayor ", "")
                  
              else:
                  name, role = name.split(", ")
                  if role.find("Regional Councillor") != -1:
                      district = f"Whitby (seat {regional_councillor_seat_number})"
                      regional_councillor_seat_number += 1
                  else:
                      district = role.replace("Town Councillor ", "")
  
                      role = "Town Councillor"

              if not NAME_RE.match(name):
                continue
              aria_label = councillor.xpath("./@aria-controls")[0]
              councillor = page.xpath(f".//div[@id='{aria_label}']")[0]
          
              image = councillor.xpath(f"//img/@src")[0]

              p = Person(primary_org="legislature", name=name, district=district, role=role)
              p.add_source(COUNCIL_PAGE)
              p.add_contact("voice", self.get_phone(councillor), "legislature")
              p.image = image

              yield p
            except ValueError:
                print(f"ERROR: {name} could not be parsed")
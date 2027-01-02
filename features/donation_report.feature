Feature: US-13 Admin donation report
  As a FoodBridge administrator
  I want a donation report with listing totals and collected food by unit
  So that I can track FoodBridge impact and follow-up needs

  Scenario: Admin sees listing totals and collected food totals per unit
    Given I am logged in as an admin
    And an available listing exists at "CB1 2AB" in 6 hours
    And a collected listing of 5 "KG" exists at "CB2 1AA"
    And a collected listing of 3 "KG" exists at "CB2 1AB"
    And a collected listing of 10 "ITEMS" exists at "CB3 1BB"
    And a collected listing of 4 "PORTIONS" exists at "CB3 1BC"
    And a withdrawn listing of 7 "KG" exists at "CB4 1CC"
    And an uncollected reservation of 6 "PORTIONS" exists at "CB5 1DD"
    When I open the donation report
    Then I see "Listings created: 7"
    And I see "Collected: 4"
    And I see "Withdrawn: 1"
    And I see "Not collected: 1"
    And I see "kg: 8"
    And I see "items: 10"
    And I see "portions: 4"

  Scenario: Non-admin cannot open the donation report
    Given I am logged in as a charity
    When I open the donation report
    Then access is refused

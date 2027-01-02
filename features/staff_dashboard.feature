Feature: US-11 Dashboard of active listings and scheduled collections
  As a FoodBridge administrator
  I want one staff dashboard of active listings and scheduled collections
  So that I can see current availability and upcoming collections at a glance

  Scenario: Admin sees active listings, counts, and scheduled collections
    Given I am logged in as an admin
    And an available listing exists at "CB1 2AB" in 6 hours
    And a reservation exists at "CB2 1AA" in 8 hours
    And a reservation exists at "CB3 1BB" in 2 hours
    And an expired listing exists at "CB4 1CC"
    And a collected reservation exists at "CB5 1DD"
    When I open the staff dashboard
    Then I see the listing at "CB1 2AB"
    And I see the listing at "CB2 1AA"
    And I see the listing at "CB3 1BB"
    And I do not see the listing at "CB4 1CC"
    And I do not see the listing at "CB5 1DD"
    And I see "Test Shop"
    And I see "Cambridge Food Bank"
    And I see "Available: 1"
    And I see "Reserved: 2"
    And "CB3 1BB" appears before "CB2 1AA"

  Scenario: Non-admin cannot open the staff dashboard
    Given I am logged in as a charity
    When I open the staff dashboard
    Then access is refused

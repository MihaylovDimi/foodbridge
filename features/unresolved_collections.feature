Feature: US-12 Admin view of unresolved collections
  As a FoodBridge administrator
  I want to see reservations whose collection deadline has passed
  So that staff can follow up with the donor and the charity

  Scenario: Admin sees overdue unconfirmed reservations with contact emails
    Given I am logged in as an admin
    And an overdue reservation exists at "CB1 2AB"
    And a collected reservation exists at "CB2 1AA"
    And a future reservation exists at "CB3 1BB"
    When I open the unresolved collections page
    Then I see the listing at "CB1 2AB"
    And I see "shop@donor.test"
    And I see "team@foodbank.test"
    And I do not see the listing at "CB2 1AA"
    And I do not see the listing at "CB3 1BB"

  Scenario: Donor sees Not collected for an overdue reservation
    Given I am logged in as a donor
    And my listing at "CB1 2AB" is an overdue reservation
    When I open the donor area
    Then I see "Not collected"

  Scenario: Non-admin cannot open the unresolved collections page
    Given I am logged in as a donor
    When I open the unresolved collections page
    Then access is refused

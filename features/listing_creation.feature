Feature: US-03 Create a food listing
  As a donor
  I want to create a listing with category, quantity, location and collection deadline
  So that charities know what is available and by when

  Scenario: AC1 A donor creates a valid listing
    Given I am logged in as a donor
    When I create a "Bakery" listing collected within 24 hours
    Then the listing is saved as "Available"

  Scenario: AC2 A listing without an address is not saved
    Given I am logged in as a donor
    When I create a "Bakery" listing without an address
    Then no listing is saved

  Scenario: AC3 A collection deadline in the past is rejected
    Given I am logged in as a donor
    When I create a "Bakery" listing collected within -1 hours
    Then I see the error "must be in the future"
    And no listing is saved

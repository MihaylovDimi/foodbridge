Feature: Donors manage their listings
  As a donor
  I want to confirm collections and keep my listings correct
  So that charities and FoodBridge staff always see the real situation

  Background:
    Given I am logged in as a donor
    And I have a listing at "CB1 2AB"

  Scenario: US-08 AC1 Confirm that a reserved donation was collected
    Given a charity has reserved my listing at "CB1 2AB"
    When I confirm that the listing at "CB1 2AB" was collected
    Then the listing at "CB1 2AB" is "Collected"

  Scenario: US-09 AC1 The donor sees who reserved a listing
    Given a charity has reserved my listing at "CB1 2AB"
    When I open the donor area
    Then I see "Reserved by Cambridge Food Bank"

  Scenario: US-10 AC3 Withdraw a donation that is no longer available
    When I withdraw my listing at "CB1 2AB"
    Then the listing at "CB1 2AB" is "Withdrawn"        